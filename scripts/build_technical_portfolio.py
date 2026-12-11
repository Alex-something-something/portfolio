"""Build the recruiter portfolio and standalone handout. All outputs stay in the local project."""
from pathlib import Path
from io import BytesIO
from copy import deepcopy
import shutil
import re
import subprocess
from PIL import Image as PILImage
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Path as GraphicsPath, Image as GraphicsImage
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
assert ROOT == Path(r'C:\Users\aleto\Projects\Gemini_Portfolio')
assert 'onedrive' not in str(ROOT).lower()
OUT = ROOT / 'output/pdf'
TMP = ROOT / 'tmp/pdfs/resume-update-2026-12-10'
OUT.mkdir(parents=True, exist_ok=True)
TMP.mkdir(parents=True, exist_ok=True)
PDF = OUT / 'Alexander_Tong_Technical_Portfolio.pdf'
HANDOUT = OUT / 'Alexander_Tong_Career_Fair_Handout.pdf'
for name, file in [('Body','arial.ttf'),('Bold','arialbd.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(Path('C:/Windows/Fonts')/file)))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold',italic='Body',boldItalic='Bold')
INK=HexColor('#172331')
MUTED=HexColor('#4b5762')
ACCENT=HexColor('#244f67')
LIGHT=HexColor('#f1f3f5')
LINE=HexColor('#ced5da')
S={
'body':ParagraphStyle('body',fontName='Body',fontSize=10.5,leading=14.1,textColor=INK,spaceAfter=5),
'small':ParagraphStyle('small',fontName='Body',fontSize=9,leading=12,textColor=MUTED,spaceAfter=5),
'caption':ParagraphStyle('caption',fontName='Body',fontSize=8.5,leading=11.1,textColor=MUTED,spaceAfter=0),
'title':ParagraphStyle('title',fontName='Bold',fontSize=24,leading=28,textColor=INK,spaceAfter=5),
'h2':ParagraphStyle('h2',fontName='Bold',fontSize=20,leading=24,textColor=INK,spaceAfter=5),
'h3':ParagraphStyle('h3',fontName='Bold',fontSize=11.5,leading=15,textColor=INK,spaceBefore=6,spaceAfter=4),
'label':ParagraphStyle('label',fontName='Bold',fontSize=9,leading=12,textColor=ACCENT,spaceAfter=5),
'metric':ParagraphStyle('metric',fontName='Bold',fontSize=17,leading=21,textColor=INK,spaceAfter=3),
'cell':ParagraphStyle('cell',fontName='Body',fontSize=9.5,leading=12.7,textColor=INK),
}
def p(text,style='body'): return Paragraph(text,S[style])
def url(route): return 'https://alexandertong.space/'+route
def link(route,label): return f'<a href="{url(route)}" color="#244f67"><u>{label}</u></a>'
def picture(path,w,h):
    with PILImage.open(ROOT/'public'/path) as src:
        im=src.convert('RGB')
        im.thumbnail((2400,1800))
        buf=BytesIO()
        im.save(buf,format='JPEG',quality=94,optimize=True)
    buf.seek(0)
    return Image(buf,width=w,height=h,kind='proportional',hAlign='CENTER')
def row(cells,widths,pad=0):
    t=Table([cells],colWidths=widths,hAlign='LEFT')
    t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),pad),('RIGHTPADDING',(0,0),(-1,-1),pad),('TOPPADDING',(0,0),(-1,-1),0),('BOTTOMPADDING',(0,0),(-1,-1),0)]))
    return t
def photos(items,widths,height):
    return row([[picture(path,w-12,height),Spacer(1,5),p(caption,'caption')] for (path,caption),w in zip(items,widths)],widths,6)
def metrics(items):
    t=row([[p(value,'metric'),p(label,'small')] for value,label in items],[174]*3,10)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),LIGHT),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
    return t
def checks(rows):
    t=Table([[p(a,'cell'),p(b,'cell')] for a,b in rows],colWidths=[130,392],hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(0,-1),LIGHT),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,-1),.5,LINE),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
    return t
def footer(c,d):
    c.saveState()
    c.setStrokeColor(LINE); c.line(45,39,567,39)
    c.setFont('Body',8); c.setFillColor(MUTED)
    c.drawString(45,26,'Alexander Tong | alto335@bu.edu | alexandertong.space')
    c.drawRightString(567,26,f'{d.page} / 7')
    c.restoreState()
def heading(number,title,role):
    return [p(number,'label'),p(title,'h2'),p(role,'small'),Spacer(1,5)]
def overview(path,title,copy,route):
    return row([[picture(path,142,112)],[p(title,'h3'),p(copy),p(link(route,'alexandertong.space/'+route),'small')]],[158,364])

S['bullet']=ParagraphStyle('bullet',parent=S['body'],leftIndent=10,firstLineIndent=-10)

def work_item(text):
    return Paragraph('&#8226; '+text,S['bullet'])

def figure_grid(figures,widths,height):
    # A shared image row fixes caption alignment without stretching either figure.
    t=Table([[f for f,c in figures],[p(c,'caption') for f,c in figures]],
            colWidths=widths,rowHeights=[height,None],hAlign='LEFT')
    t.setStyle(TableStyle([('VALIGN',(0,0),(-1,0),'MIDDLE'),('VALIGN',(0,1),(-1,1),'TOP'),
        ('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),
        ('TOPPADDING',(0,0),(-1,-1),0),('TOPPADDING',(0,1),(-1,1),5),
        ('BOTTOMPADDING',(0,0),(-1,-1),0)]))
    return t

def adapter_fea_figure(height):
    path = ROOT / 'public/Pictures/Plummer/Shaker-Analysis.png'
    with PILImage.open(path) as image:
        image_width, image_height = image.size
    # Show the model without the old maximum-displacement callout and scale.
    crop_left, crop_right = 188, 1050
    scale = height / image_height
    width = (crop_right - crop_left) * scale
    figure = Drawing(width, height, hAlign='CENTER')
    clip = GraphicsPath(isClipPath=True, strokeColor=None, fillColor=None)
    clip.moveTo(0, 0)
    clip.lineTo(width, 0)
    clip.lineTo(width, height)
    clip.lineTo(0, height)
    clip.closePath()
    figure.add(clip)
    figure.add(GraphicsImage(-crop_left * scale, 0, image_width * scale, height, str(path)))
    return figure

def course_chart():
    d=Drawing(522,126)
    d.add(String(0,112,'Measured course completion times',fontName='Bold',fontSize=10,fillColor=INK))
    left=55; scale=4.15
    d.add(Line(left+90*scale,4,left+90*scale,100,strokeColor=INK,strokeWidth=1,strokeDashArray=[3,3]))
    d.add(String(left+90*scale+6,88,'90 s limit',fontName='Body',fontSize=9,fillColor=INK))
    for i,v in enumerate([77,79,85,70,74,86]):
        y=88-i*16
        d.add(String(0,y+2,f'Run {i+1}',fontName='Body',fontSize=9,fillColor=INK))
        d.add(Rect(left,y,v*scale,10,fillColor=ACCENT,strokeColor=None))
        d.add(String(left+v*scale-30,y+1,f'{v} s',fontName='Bold',fontSize=9,fillColor=HexColor('#ffffff')))
    return d

def acceleration_chart():
    d=Drawing(330,168)
    d.add(String(8,151,'Calculated force-limited acceleration',fontName='Bold',fontSize=11,fillColor=INK))
    for label,mass,value,y in [('Original','3.19 kg',22.9,99),('Revised','1.90 kg',32.2,43)]:
        d.add(String(8,y+22,f'{label} adapter: {mass}',fontName='Body',fontSize=10,fillColor=INK))
        d.add(Rect(8,y,value*8.1,15,fillColor=ACCENT,strokeColor=None))
        d.add(String(14+value*8.1,y+3,f'{value} g',fontName='Bold',fontSize=10,fillColor=INK))
    d.add(String(8,9,'Both cases include a 0.50 kg payload and 0.77 kg armature.',fontName='Body',fontSize=9,fillColor=MUTED))
    return d


def public_diagram(identifier,w,h):
    source=(ROOT/'content/culturon.html').read_text(encoding='utf-8')
    svg=next(x for x in re.findall(r'<svg\b.*?</svg>',source,re.S) if f'id="{identifier}"' in x)
    svg=svg.replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" ',1)
    svg=svg.replace('Inter, sans-serif','Arial, sans-serif')
    source_path=TMP/(identifier+'.svg')
    image_path=TMP/(identifier+'.png')
    source_path.write_text(svg,encoding='utf-8')
    subprocess.run(['node','-e',
        "require('sharp')(process.argv[1],{density:240}).flatten({background:'#ffffff'}).png().toFile(process.argv[2]).catch(e=>{console.error(e);process.exit(1)})",
        str(source_path),str(image_path)],cwd=ROOT,check=True)
    return picture(image_path,w,h)

story=[
p('ALEXANDER TONG','title'),
p('Mechanical Engineering Portfolio','h3'),
p('Boston University | B.S. Mechanical Engineering, Aerospace Concentration<br/>Expected May 2028 | alto335@bu.edu | 860-706-3624 | '+link('','alexandertong.space'),'small'),
p('I design, analyze, machine, and test mechanical hardware. My work includes laboratory equipment, plasma-reactor sampling hardware, and rocket recovery mechanisms.'),
Spacer(1,5),
overview('Pictures/Plummer/Shaker-Plate-On-Shaker.jpg','Vibration-test hardware | page 2',
'Applied DFM, descoping, and in-house machining to reduce plate-and-bolt hardware cost by 93.9% ($71.11 vs. a $1,170 outsourcing estimate, excluding labor). A 40.4% lighter adapter raises calculated force-limited acceleration capacity by 40.7%.','plummer/'),
Spacer(1,10),
row([[public_diagram('culturon-rack-title',142,104)],[p('Culturon internship | page 3','h3'),p('I designed three sheet-metal sampling-rack variants in Onshape and mapped nanoparticle deposition across four chamber elevations and magnetic configurations. I presented the findings and contamination-prevention proposals to the scale-up team.'),p(link('culturon/','alexandertong.space/culturon/'),'small')]],[158,364]),
Spacer(1,10),
overview('Pictures/CO2/Manufactured-Piercer-Card.webp','Rocket recovery system | page 4',
'I co-led recovery development and co-developed CO2 deployment hardware. Following an initial integrated failure, a retest achieved separation at reduced retention force. Full-retention deployment remains unverified.','project_recovery/'),
Spacer(1,6),
p('More projects','h3'),
p('<b>Vacuum chamber and testing, page 5:</b> Designed a 352 L chamber, door, adapter, and seal. Operated reduced-pressure component trials at a reported 0.011 atm.','small'),
p('<b>Supersonic fairing, page 6:</b> Led a four-person trade and ran a Mach 2.81 SST baseline yielding 58.2 lbf simulated drag. Thermal modeling, validation, and adjoint workflow development are in progress.','small'),
p('<b>Line-following vehicle, page 7:</b> Designed, wired, and programmed a payload vehicle. Six recorded runs met the 90-second course limit.','small'),
p('Culturon diagrams are simplified public illustrations. Proprietary geometry and additional results are omitted.','caption'),
PageBreak(),
*heading('01 / DESIGN, ANALYSIS, AND MANUFACTURING','Vibration-test adapter',
'Boston University Plummer Laboratory | Mechanical Engineering Intern | June 2026-present'),
p('The lab needed an adapter to mount a buckling-element research fixture to a vibration shaker. I designed and machined the plate, modified the bolts, and analyzed the assembly. The hardware is installed.'),
metrics([('40.4% lighter','Adapter geometry: 3.19 to 1.90 kg'),('93.9% lower cost','Plate and bolts: $71.11 vs. $1,170 outsourcing estimate, excluding labor'),('+40.7%','Calculated force-limited acceleration with the same 0.50 kg payload')]),
Spacer(1,10),
figure_grid([(adapter_fea_figure(145),'SolidWorks FEA model of the shaker adapter, cropped to show plate geometry.'),(picture('Pictures/Plummer/Shaker-Plate-On-Shaker.jpg',180,145),'My machined adapter installed on the shaker.')],[330,192],145),
Spacer(1,5),
p('My work','h3'),
work_item('Applied <b>DFM, descoping, and in-house machining</b>. Created CAD, drawings, and G-code, milled on a <b>Haas VF-2</b>, and checked the +/-0.005 in drawing tolerance with calipers.'),
work_item('Drilled <b>5 mm axial bores in M10 steel bolts</b> to fit the shaker interface after unsuccessful stainless-steel machining attempts. Checked the reduced bolt section and plate under preload and external load.'),
p('Analysis results and limits','h3'),
checks([
('Plate criterion','Selected a <b>1.27 mm</b> L/240 displacement limit for the 12 in plate span.'),
('Vibration response','Modal FEA: <b>125.9 Hz</b> first mode. At 20.1 Hz with a 3 kg payload and 13 mm peak-to-peak prescribed base motion, harmonic FEA predicted <b>0.44 mm</b> relative deflection against the <b>1.27 mm</b> displacement limit. Conservative hand calculation: <b>0.64 mm</b>.'),
('Mass trade','With the same 0.50 kg payload and 0.77 kg shaker armature, calculated force-limited acceleration rises from 22.9 to 32.2 times standard gravity. The gain applies to the force-limited plateau. The 3 kg structural case uses a separate load.'),
('Bolted joint','Calculated static bolt tensile-yield factor: 1.49. Minimum factor across bearing, thread-shear, and pull-through checks: 2.46. Fatigue and preload scatter were not quantified.')
]),
Spacer(1,8),
p('The harmonic model prescribed motion above the GW-V100\'s 12.7 mm rated travel. The structural predictions await measured correlation. Drawings and analysis: '+link('plummer/','alexandertong.space/plummer/'),'small'),
PageBreak(),

*heading('02 / INDUSTRIAL SAMPLING AND CHARACTERIZATION','Culturon: sampling hardware and deposition',
'Mechanical Engineering Intern | Sydney, Australia | February-June 2026'),
p('The scale-up team needed to understand where nanoparticles accumulated in a plasma reactor. I designed sampling hardware, planned and ran the deposition study, and presented contamination-prevention proposals.'),
metrics([('Adhesive-free','Designed three sheet-metal sampling-rack variants for reactor ports'),('First full map','Company\'s first chamber-wide deposition study across four elevations'),('92.2% reduction','Faraday-cage contamination result verified using ImageJ')]),
Spacer(1,10),
figure_grid([(public_diagram('culturon-map-title',204,174),'Sampling plan. Positions and geometry are abstracted.'),(public_diagram('culturon-rack-title',294,174),'Rack function. Dimensions and production geometry are omitted.')],[216,306],174),
p('My work','h3'),
work_item('<b>Designed three adhesive-free rack variants</b> and deposition coupons in Onshape for horizontal and vertical sampling through reactor ports. Accounted for bend reliefs, flange dimensions, fabrication tolerances, and assembly clearances. Considered conductivity and wall geometry to limit flow and field disturbance.'),
work_item('Planned and executed the company\'s first chamber-wide deposition study. Used <b>SEM, optical microscopy, and ImageJ</b> to validate magnetic polarity-dependent deposition. Verified a <b>92.2% contamination reduction</b> with a Faraday cage using ImageJ.'),
work_item('Applied particle-inertia and Stokes-number analysis to proposed pump-port geometry changes, and electromagnetic reasoning to an electron-curtain concept.'),
p('Result and current status','h3'),
p('<b>Presented the findings and prevention proposals to technical leads and the scale-up team.</b> The observed deposition patterns supported a working hypothesis for particle transport. The proposed prevention hardware was not built or validated during my internship.'),
p('Proprietary geometry, process parameters, and additional numerical results are omitted under NDA.','small'),
p('Public project description and simplified diagrams: '+link('culturon/','alexandertong.space/culturon/'),'small'),
PageBreak(),
*heading('03 / RECOVERY MECHANISMS AND INTEGRATION','Argo separation and recovery system',
'Boston University Rocket Propulsion Group | Subsystem Co-Lead | June 2025-present'),
p('Argo needs to separate its nosecone and deploy drogue and main parachutes. I co-led recovery development, sized and selected hardware, contributed to the CO2 deployment redesign, and led integrated-test operations.'),
metrics([('CO2 separation','Achieved in an integrated retest at reduced retention force'),('2 integrated tests','CO2 deployment trials in the complete recovery assembly'),('4 reviews','Conceptual through critical design')]),
Spacer(1,10),
figure_grid([(picture('Pictures/CO2/Manufactured-Piercer-Card.webp',182,116),'Built CO2 cartridge and piercer. Shared three-person development.'),(picture('Pictures/CO2/Piercer-Cross-Section.webp',316,116),'CAD section. Cartridge at left, piercer housing at right.')],[194,328],116),
p('My work','h3'),
work_item('Compared five load methods and selected the <b>823 lbf opening and 1,230 lbf snatch-load estimates</b> for hardware sizing. Planned nosecone separation and drogue deployment near apogee, followed by main release at 2,000 ft above ground.'),
work_item('<b>Proposed CO2 deployment after integrated black-powder failures.</b> Contributed CAD, machining, and mass optimization using separate <b>2.01 hoop</b> and <b>6.31 thread-shear</b> checks; vacuum-tested the finalized system.'),
work_item('Redesigned and machined separate Catclaw cable-cutter bodies. Reduced body mass <b>49.5%</b>; restraint release succeeded in <b>8 of 8 trials</b> at the selected setting.'),
work_item('Authored sea-level integrated-test procedures and led crew briefings and fire/abort decisions. Inspection and failure assessment were collaborative.'),
p('Integrated-test results','h3'),
checks([
('Initial CO2 trial','The cartridge discharged, but the nosecone did not separate. Visible discharge through the wiring port identified a leakage path.'),
('Subsequent retest','The assembly achieved separation at reduced retention force. Full-retention deployment and flight performance remain unverified.')
]),
Spacer(1,8),
p('Chamber design and reduced-pressure component testing are covered separately on page 5. Recovery hardware and integrated-test history: '+link('project_recovery/','alexandertong.space/project_recovery/'),'small'),
PageBreak(),
*heading('04 / VACUUM EQUIPMENT AND COMPONENT TESTING','Vacuum chamber and reduced-pressure testing',
'Boston University Rocket Propulsion Group | Chamber Design and Test Operations'),
p('The recovery team needed a reduced-pressure environment for component tests. I designed the complete 352 L chamber assembly, including its door, tube adapter, and face seal, and operated the equipment with my co-lead.'),
metrics([('2.12 FOS','Calculated door yield factor under the 1,663 lbf design load'),('~1.1% of atm','Reported 0.011 atm chamber pressure, with instrument uncertainty'),('Groove corrected','Face-seal gland fill corrected before fabrication')]),
Spacer(1,10),
figure_grid([(picture('Pictures/Vacuum/Chamber-Full.webp',223,174),'Built chamber with door open. My co-lead supported fabrication and contributed the clamps.'),(picture('Pictures/Vacuum/Door-CAD.png',275,174),'My CAD: removable door and tube adapter. The face seal closes their interface.')],[235,287],174),
p('My work','h3'),
work_item('Sized the <b>0.25 in 6061-T6 door</b> for a 14.7 psi differential across a 12 in unsupported diameter. The recorded calculation gives a <b>2.12 factor against yield</b>.'),
work_item('Sized the adapter and face seal using the Parker O-Ring Handbook. <b>Corrected excessive gland fill before fabrication.</b>'),
work_item('Reused available pumps and stock. A Robinair pump handled initial evacuation, followed by an Alcatel pump for lower pressure. The setup reached its reported condition in approximately <b>30 minutes</b>.'),
p('Testing and current status','h3'),
p('Operated dozens of black-powder, CO2-piercer, and flight-computer component trials, and iterated plumbing, gauges, and the evacuation procedure with my co-lead. These reduced-pressure trials were separate from sea-level integrated deployment tests.'),
checks([
('Instrumentation','My co-lead developed the pressure instrumentation and acquisition software and led pressure-data analysis.'),
('Pressure uncertainty','The physical gauge and transducer often differed by more than 0.5 inHg. The reported 0.011 atm is approximate and does not establish a precise altitude equivalent.')
]),
Spacer(1,8),
p('The chamber operated at reduced pressure. Door stress and deflection remain calculated, rather than measured. Chamber design and testing: '+link('project_vacuum/','alexandertong.space/project_vacuum/'),'small'),
PageBreak(),
*heading('05 / AERODYNAMIC ANALYSIS','Supersonic downcomer fairing',
'Boston University Rocket Propulsion Group | Project Lead | August 2026-present'),
p('The fairing covers an external propellant pipe on Argo. I lead a four-person comparison of designs for supersonic drag, thermal loading, attachment, and manufacturing constraints.'),
metrics([('Mach 2.0-2.81','Supersonic design range selected from the simulated trajectory'),('3 concepts','Shared analysis of teammate-developed geometries'),('58.2 lbf','Simulated legacy-fairing drag; validation in progress')]),
Spacer(1,12),
photos([('Pictures/Aerocover/Icarus-Built-Cover.webp','Legacy Icarus fairing used as the CFD baseline. This hardware was not designed by me.'),('Pictures/Aerocover/CoDR-Flight-Profile.webp','Simulated flight trajectory used to select analysis conditions. It is not flight-test data.')],[200,322],158),
p('My contribution','h3'),
p('I developed first-order drag and thermal screening calculations and led the conceptual design review. I used dynamic pressure as well as Mach number to select comparison conditions, and evaluated attachment and manufacturing options alongside aerodynamic shape.'),
p('I ran a k-omega SST Fluent baseline at Mach 2.81 and 33,000 ft with approximately one million cells, yielding <b>58.2 lbf simulated drag</b>. I am developing a steady-state thermal-resistance model of the fairing, enclosed air, and multilayer hose against its supplier-listed <b>212 F</b> operating limit.'),
p('Concept development','h3'),
photos([('Pictures/Aerocover/Quinn-Concept.webp','Quinn Colleran: concept geometry.'),('Pictures/Aerocover/Hannah-Leading-Profile.webp','Hannah Ruan: leading-profile study.'),('Pictures/Aerocover/Aaron-Boattail.webp','Aaron Lin: boattail study.')],[174,174,174],80),
p('What remains to be shown','h3'),
p('I am authoring a vehicle-specific Fluent guide for pressure, drag, wall shear, heat transfer, and adjoint optimization, with <b>NACA RM L55G28a validation in progress</b>. No validated drag reduction or final candidate ranking has been established.'),
p('Analysis basis, concept credits, and design trade: '+link('project_aerocover/','alexandertong.space/project_aerocover/'),'small'),
PageBreak(),
*heading('06 / MECHANICAL AND CONTROLS INTEGRATION','Line-following payload vehicle',
'Boston University | EK210 course project | Four-person team led by me'),
p('The vehicle had to carry a 250 g payload along a 12 ft course, detect obstacles, and finish within 90 seconds. I designed the chassis and motor mounts, assembled and wired the vehicle, wrote the Arduino control, and ran the tests.'),
metrics([('6 / 6 runs','Recorded course completions below the 90-second limit'),('12.8% time margin','Mean 78.5 s vs. the 90 s limit, carrying a 250 g payload'),('63% under budget','$73.94 in components vs. the $200 budget')]),
Spacer(1,10),
photos([('Pictures/Robot/Vehicle.jpg','Assembled vehicle with payload platform, electronics, and drivetrain.'),('Pictures/Robot/Chassis.png','My chassis layout integrates the motors, sensors, electronics, and payload.')],[261,261],135),
p('Changes made during development','h3'),
p('The first prototype used stepper motors. After measuring speed and torque under load, I switched to four 6 V DC motors with differential steering. One Arduino Uno reads two infrared line sensors and a forward obstacle sensor.'),
p('I designed a 3D-printed PLA chassis and laser-cut acrylic motor mounts. Sensor calibration changed obstacle stopping distances from 4-9 cm in the first two course trials to 10-13 cm in the final four.'),
Spacer(1,5),
course_chart(),
p('Source: final-report Table 4. All six runs carried the stated payload. These trials demonstrate the tested course configuration, not a general reliability rate.','caption'),
p('Test limits','h3'),
p('Obstacle detection depended on distance and target shape. Angled targets remained harder to detect, so the recorded stopping distances do not establish a universal minimum clearance.','body'),
p('CAD, control logic, and recorded tests: '+link('robot/','alexandertong.space/robot/'),'small'),

]
doc=SimpleDocTemplate(str(PDF),pagesize=(612,792),leftMargin=45,rightMargin=45,topMargin=34,bottomMargin=53,
title='Alexander Tong - Mechanical Engineering Portfolio',author='Alexander Tong',
subject='Recruiter portfolio revised December 11, 2026')
handout_story=deepcopy(story[:next(i for i,f in enumerate(story) if isinstance(f,PageBreak))])
doc.build(story,onFirstPage=footer,onLaterPages=footer)
reader=PdfReader(PDF)
assert len(reader.pages)==7, f'Expected 7 pages, got {len(reader.pages)}'
texts=[pg.extract_text() for pg in reader.pages]
for i,phrase in enumerate(['Mechanical Engineering Portfolio','Vibration-test adapter','Culturon: sampling hardware and deposition','Argo separation and recovery system','Vacuum chamber and reduced-pressure testing','Supersonic downcomer fairing','Line-following payload vehicle']):
    assert phrase in texts[i],(i,phrase)
assert all('\ufffd' not in t for t in texts)
assert 'FEA model of the shaker adapter' in texts[1]
assert '0.44 mm' in texts[1] and '125.9 Hz' in texts[1]
assert '$71.11' in texts[1] and '1.49' in texts[1] and 'reduced retention force' in texts[3]
assert '77 s' in texts[6] and 'in progress' in texts[5]
assert '0.011 atm' in texts[4] and 'not built or validated' in texts[2]
# Rebuild the front page without references to pages absent from the handout.
def clean_handout(value):
    if isinstance(value,Paragraph):
        text=value.text
        for marker in [f' | page {i}' for i in range(2,8)]+[f', page {i}' for i in range(2,8)]:
            text=text.replace(marker,'')
        return Paragraph(text,value.style)
    if isinstance(value,list): return [clean_handout(x) for x in value]
    if isinstance(value,tuple): return tuple(clean_handout(x) for x in value)
    if isinstance(value,Table): value._cellvalues=clean_handout(value._cellvalues)
    return value
def handout_footer(c,d):
    c.saveState()
    c.setStrokeColor(LINE); c.line(45,39,567,39)
    c.setFont('Body',8); c.setFillColor(MUTED)
    c.drawString(45,26,'Alexander Tong | alto335@bu.edu | alexandertong.space')
    c.drawRightString(567,26,'Dec. 10, 2026')
    c.restoreState()
handout_doc=SimpleDocTemplate(str(HANDOUT),pagesize=(612,792),leftMargin=45,rightMargin=45,topMargin=34,bottomMargin=53,
title='Alexander Tong - Career Fair Project Handout',author='Alexander Tong')
handout_doc.build(clean_handout(handout_story),onFirstPage=handout_footer)
handout_reader=PdfReader(HANDOUT)
assert len(handout_reader.pages)==1
assert 'page 2' not in handout_reader.pages[0].extract_text()
(OUT/'portfolio-text-check.txt').write_text('\n\n'.join(texts),encoding='utf-8')
# These are local website assets only. This script does not publish or deploy.
for source in [PDF,HANDOUT]:
    shutil.copy2(source,ROOT/'public/Reports'/source.name)
print(f'Built {PDF}: {len(reader.pages)} pages, {PDF.stat().st_size:,} bytes')
print(f'Built {HANDOUT}: 1 page, {HANDOUT.stat().st_size:,} bytes')
print('Words per page:',[len(t.split()) for t in texts])

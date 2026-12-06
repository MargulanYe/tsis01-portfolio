"""Render documentation views matching the editable Mermaid/PlantUML models.

These views are drawn with ReportLab, not claimed to be Mermaid/PlantUML output.
The editable model files remain the source supplied for assessment.
"""
from pathlib import Path
from math import atan2, cos, sin, pi
import subprocess
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/design'
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
pdfmetrics.registerFont(TTFont('Diagram', FONT))
pdfmetrics.registerFont(TTFont('DiagramBold', BOLD))
INK, BLUE, MUTED = map(HexColor, ['#171d29', '#2448ce', '#596579'])
W, H = 1000, 760

def text(c, x, y, value, size=13, bold=False, center=True, color=INK):
    c.setFillColor(color)
    c.setFont('DiagramBold' if bold else 'Diagram', size)
    for i, line in enumerate(value.split('\n')):
        if center: c.drawCentredString(x, y-i*(size+5), line)
        else: c.drawString(x, y-i*(size+5), line)

def box(c, x, y, w, h, label, fill='#f2f5fb', size=12):
    c.setFillColor(HexColor(fill)); c.setStrokeColor(HexColor('#bbc6dd'))
    c.roundRect(x, y, w, h, 8, fill=1, stroke=1)
    lines=len(label.split('\n'))
    text(c,x+w/2,y+h/2+(lines-1)*(size+5)/2-4,label,size)

def arrow(c,x1,y1,x2,y2,label='',dashed=False,label_dy=8):
    c.setStrokeColor(BLUE); c.setFillColor(BLUE); c.setLineWidth(1.4)
    c.setDash([5,4] if dashed else [])
    c.line(x1,y1,x2,y2); c.setDash([])
    a=atan2(y2-y1,x2-x1); p=c.beginPath(); p.moveTo(x2,y2)
    p.lineTo(x2-8*cos(a-pi/7),y2-8*sin(a-pi/7))
    p.lineTo(x2-8*cos(a+pi/7),y2-8*sin(a+pi/7)); p.close()
    c.drawPath(p,fill=1,stroke=0)
    if label: text(c,(x1+x2)/2,(y1+y2)/2+label_dy,label,10,color=MUTED)

def start(name,title,subtitle):
    c=canvas.Canvas(str(OUT/(name+'.pdf')),pagesize=(W,H))
    c.setTitle(title); c.setAuthor('Portfolio project')
    c.setFillColor(HexColor('#ffffff'));c.rect(0,0,W,H,fill=1,stroke=0)
    text(c,40,H-45,title,23,True,False)
    text(c,40,H-73,subtitle,12,False,False,MUTED)
    return c

def finish(c,name,source):
    text(c,40,25,'Editable source: '+source+'  |  Documentation view drawn with ReportLab',10,False,False,MUTED)
    c.save()
    subprocess.run(['pdftoppm','-f','1','-singlefile','-scale-to','1800','-png',str(OUT/(name+'.pdf')),str(OUT/name)],check=True)

c=start('sequence','Language switching','Stable section anchors, translated metadata, guarded preference storage')
xs=[130,370,620,865]
for x,label in zip(xs,['Visitor','Portfolio page','Localization module','Browser localStorage']):
    box(c,x-105,620,210,48,label, size=12)
    c.setStrokeColor(HexColor('#bdc6d7'));c.setDash([4,5]);c.line(x,615,x,85);c.setDash([])
arrow(c,xs[0],590,xs[1],590,'Choose RU, KZ or EN')
arrow(c,xs[1],550,xs[2],550,'Request language code')
box(c,535,482,170,42,'Validate ru / kk / en',fill='#eaf0ff',size=12)
arrow(c,xs[2],455,xs[1],455,'Update text, metadata and active control')
box(c,265,390,460,40,'Keep fragment, focus and project filter',fill='#fff4db',size=12)
arrow(c,xs[2],365,xs[3],365,'Save language preference')
c.setStrokeColor(HexColor('#bac5d8'));c.rect(500,140,470,195,stroke=1,fill=0)
text(c,515,316,'alt',11,True,False)
text(c,540,295,'Storage available',11,False,False,MUTED)
arrow(c,xs[3],267,xs[2],267,'Preference saved',True)
c.setDash([4,4]);c.line(500,240,970,240);c.setDash([])
text(c,540,219,'Storage denied',11,False,False,MUTED)
arrow(c,xs[3],193,xs[2],193,'Storage exception',True)
text(c,735,161,'Continue with in-memory language',11,color=MUTED)
arrow(c,xs[1],105,xs[0],105,'Translated page at same section',True)
finish(c,'sequence','docs/design/sequence.mmd')

c=start('component','Static portfolio components','Public files are isolated from reports, source history and account credentials')
box(c,325,585,350,70,'InfinityFree static release\nHTML, CSS, JavaScript and local SVG',size=13)
c.setFillColor(HexColor('#fafbfe'));c.setStrokeColor(HexColor('#afbdd6'))
c.roundRect(185,160,660,375,12,stroke=1,fill=1)
text(c,215,508,'Browser',15,True,False)
box(c,225,392,220,78,'Semantic page\nindex.html',size=13)
box(c,545,392,255,78,'Application interactions\nassets/app.js',size=13)
box(c,225,250,220,78,'Visual system\nassets/styles.css',size=13)
box(c,545,250,255,78,'Profile and translations\nassets/content.js',size=13)
box(c,545,180,255,46,'localStorage: language + theme',size=11)
box(c,25,404,125,60,'Visitor',size=13)
box(c,245,65,370,58,"Visitor's email application\nSeparate from this website",size=13)
arrow(c,500,585,335,470,'HTTPS delivery',label_dy=10)
arrow(c,150,434,225,434,'interact',label_dy=10)
arrow(c,545,430,445,430,'safe DOM updates',label_dy=12)
arrow(c,335,392,335,328,'presentation',label_dy=0)
arrow(c,670,392,670,328,'read content',label_dy=0)
arrow(c,800,410,825,410)
arrow(c,825,410,825,203)
arrow(c,825,203,800,203)
text(c,892,310,'Guarded\npreference\naccess',11,color=MUTED)
arrow(c,250,392,205,392)
arrow(c,205,392,205,94,dashed=True)
arrow(c,205,94,245,94,'mailto',True)
text(c,650,90,'User opens the draft.\nThe site does not send it.',12,False,False,MUTED)
finish(c,'component','docs/design/component.puml')

(OUT/'diagram-rendering.md').write_text('# Diagram render provenance\n\nThe sequence and component PNG/PDF views were drawn with `tools/render_design.py` (ReportLab) to match the accompanying editable Mermaid and PlantUML sources. They are not claimed to be output from a Mermaid or PlantUML engine. The source diagrams remain editable and authoritative; changes to them require updating and reviewing the matching documentation view.\n',encoding='utf-8')
print('Rendered sequence and component documentation views.')

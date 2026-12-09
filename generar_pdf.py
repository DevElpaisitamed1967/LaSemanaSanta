import json, os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, KeepTogether, Flowable, Image, HRFlowable
from reportlab.lib.utils import ImageReader

BASE=os.path.dirname(__file__)
with open(os.path.join(BASE,'contenido.json'),encoding='utf-8') as f: data=json.load(f)
OUT=os.path.join(BASE,'La_Semana_Santa_Oraciones_por_Dia.pdf')
for name,path in [('DejaVu','C:/Windows/Fonts/arial.ttf'),('DejaVu-Bold','C:/Windows/Fonts/arialbd.ttf')]:
    if os.path.exists(path): pdfmetrics.registerFont(TTFont(name,path))
regular='DejaVu' if 'DejaVu' in pdfmetrics.getRegisteredFontNames() else 'Helvetica'
bold='DejaVu-Bold' if 'DejaVu-Bold' in pdfmetrics.getRegisteredFontNames() else 'Helvetica-Bold'
ink=colors.HexColor('#27312d'); muted=colors.HexColor('#68746c'); accent=colors.HexColor('#8a5834'); paper=colors.HexColor('#f6f2e9'); soft=colors.HexColor('#eee9df')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='CoverTitle',fontName=bold,fontSize=32,leading=37,textColor=ink,alignment=TA_CENTER,spaceAfter=8))
styles.add(ParagraphStyle(name='CoverSub',fontName=regular,fontSize=13,leading=19,textColor=muted,alignment=TA_CENTER))
styles.add(ParagraphStyle(name='DayTitle',fontName=bold,fontSize=21,leading=25,textColor=ink,spaceAfter=4))
styles.add(ParagraphStyle(name='DayName',fontName=bold,fontSize=9,leading=13,textColor=accent,spaceAfter=6))
styles.add(ParagraphStyle(name='SectionX',fontName=bold,fontSize=12,leading=15,textColor=accent,spaceBefore=9,spaceAfter=4))
styles.add(ParagraphStyle(name='BodyX',fontName=regular,fontSize=10.2,leading=15,textColor=ink,spaceAfter=6))
styles.add(ParagraphStyle(name='SmallX',fontName=regular,fontSize=8.5,leading=12,textColor=muted))
styles.add(ParagraphStyle(name='StationX',fontName=bold,fontSize=10.5,leading=14,textColor=ink,spaceBefore=6,spaceAfter=2))
SPRITE_CACHE={path:ImageReader(path) for path in [os.path.join(BASE,'imagenes','semana-1-infantil.png'),os.path.join(BASE,'imagenes','triduo-pascua-infantil.png')]}
class SpriteCrop(Flowable):
    def __init__(self,path,index,width=4.7*inch,height=1.85*inch):
        Flowable.__init__(self);self.path=path;self.index=index;self.width=width;self.height=height
    def draw(self):
        c=self.canv
        c.saveState()
        p=c.beginPath();p.rect(0,0,self.width,self.height);c.clipPath(p,stroke=0,fill=0)
        w=self.width*2;h=self.height*2
        dx=(self.index%2)*self.width;dy=(1-(self.index//2))*self.height
        c.drawImage(self.path,-dx,-dy,width=w,height=h,mask='auto',preserveAspectRatio=False)
        c.restoreState()
def page(canvas,doc):
    canvas.saveState();w,h=letter
    canvas.setFillColor(paper);canvas.rect(0,0,w,0.25*inch,fill=1,stroke=0)
    canvas.setStrokeColor(colors.HexColor('#ded8ca'));canvas.line(doc.leftMargin,h-0.48*inch,w-doc.rightMargin,h-0.48*inch)
    canvas.setFont(regular,8);canvas.setFillColor(muted);canvas.drawString(doc.leftMargin,h-0.37*inch,'SEMANA SANTA · GUÍA DE ORACIÓN')
    canvas.drawRightString(w-doc.rightMargin,0.36*inch,str(doc.page))
    canvas.restoreState()
doc=SimpleDocTemplate(OUT,pagesize=letter,rightMargin=.68*inch,leftMargin=.68*inch,topMargin=.68*inch,bottomMargin=.6*inch,title='Semana Santa - Oraciones por día',author='Guía de oración')
story=[]
story += [Spacer(1,.35*inch),Paragraph('SEMANA SANTA',styles['CoverTitle']),Paragraph('Oraciones para cada día',styles['CoverSub']),Spacer(1,8),Paragraph('Del Domingo de Ramos al Domingo de Pascua',styles['CoverSub']),Spacer(1,18),SpriteCrop(os.path.join(BASE,'imagenes','semana-1-infantil.png'),0,width=3.8*inch,height=3.8*inch),Spacer(1,9),Paragraph('Una guía devocional para rezar en familia o en comunidad',styles['CoverSub']),Spacer(1,16),Paragraph('Ocho jornadas · Oraciones tradicionales · Vía Crucis completo',styles['SmallX']),PageBreak()]
story += [Paragraph('Cómo usar esta guía',styles['DayTitle']),Paragraph('Elige el día y reserva unos minutos de silencio. Puedes comenzar haciendo la Señal de la Cruz, leer la reflexión, rezar la oración del día y presentar tus intenciones. En el Viernes Santo encontrarás las catorce estaciones del Vía Crucis.',styles['BodyX']),Paragraph('Las oraciones diarias son meditaciones devocionales originales. Esta guía es para la oración personal y familiar; no sustituye el misal ni los textos propios de las celebraciones litúrgicas.',styles['BodyX']),Paragraph('Oración para iniciar',styles['SectionX']),Paragraph(data['fixed'][0]['text'],styles['BodyX']),PageBreak()]
for i,d in enumerate(data['days']):
    story.append(SpriteCrop(os.path.join(BASE,'imagenes','semana-1-infantil.png' if i<4 else 'triduo-pascua-infantil.png'),i if i<4 else i-4,width=2.45*inch,height=2.45*inch))
    story += [Spacer(1,8),Paragraph(d['name'].upper(),styles['DayName']),Paragraph(d['title'],styles['DayTitle']),Paragraph('<b>Para contemplar:</b> '+d['theme'],styles['BodyX']),Paragraph('<b>Versión infantil:</b> '+d['child'],styles['BodyX']),Paragraph('<b>Reflexión:</b> '+d['adult'],styles['BodyX']),Paragraph('Oración del día',styles['SectionX']),Paragraph(d['prayer'],styles['BodyX'])]
    if d['id']=='viernes':
        story += [Paragraph('Vía Crucis',styles['SectionX']),Paragraph('En cada estación: guarda un momento de silencio, lee la meditación y responde: <b>Te adoramos, Cristo, y te bendecimos, porque por tu santa cruz redimiste al mundo.</b>',styles['BodyX'])]
    if d['id']=='pascua':
        regina=next(x['text'] for x in data['fixed'] if x['name'].startswith('Regina'))
        story += [Paragraph('Regina Caeli',styles['SectionX']),Paragraph(regina,styles['BodyX'])]
    story.append(PageBreak())
story += [Paragraph('Vía Crucis',styles['DayTitle']),Paragraph('Señor Jesús, acompáñanos al recorrer el camino de tu cruz. Enséñanos a reconocer tu rostro en quienes sufren y a servir con compasión.',styles['BodyX'])]
response='Te adoramos, Cristo, y te bendecimos, porque por tu santa cruz redimiste al mundo.'
for i,s in enumerate(data['stations'],1):
    story.append(KeepTogether([Paragraph(str(i)+'. '+s['title'],styles['StationX']),Paragraph('<b>Respuesta:</b> '+response,styles['SmallX']),Paragraph('<b>Meditemos:</b> '+s['med'],styles['BodyX'])]))
story += [Paragraph('Oraciones tradicionales',styles['DayTitle']),Paragraph('Textos para acompañar la oración de cada día.',styles['BodyX'])]
for p in data['fixed']:
    story += [Paragraph(p['name'],styles['SectionX']),Paragraph(p['text'],styles['BodyX'])]
story += [Spacer(1,9),HRFlowable(width='100%',thickness=.6,color=colors.HexColor('#ded8ca')),Spacer(1,8),Paragraph('Guía devocional personal y familiar. Las obras clásicas aparecen en la versión web con su fuente y atribución.',styles['SmallX'])]
doc.build(story,onFirstPage=page,onLaterPages=page)
print(OUT)

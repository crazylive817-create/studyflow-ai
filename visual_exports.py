"""StudyFlow visual export engine, version 5. Original layouts; no Canva assets."""
import io,re,textwrap
from pathlib import Path
from html import escape

PALETTES={
 'spark':('Spark Canvas','25254D','6644C8','F8F6FF','FFFFFF','EAE4FF','FAD779','FFFFFF'),
 'atlas':('Academic Atlas','132F46','087E80','F3F8F8','FFFFFF','DDEFEF','F4C966','FFFFFF'),
 'pastel':('Pastel Notebook','44365F','7653A6','FFF8F0','FFFFFF','EDE2F8','E7A79E','FFFFFF'),
 'exam':('Exam Focus','24334C','AD4D25','FFF8EF','FFFFFF','FCE5D2','F2C35B','FFFFFF'),
 'night':('Midnight Lab','EFF7FF','69E4CB','142438','1C3046','29455A','F4C966','142438')}

def tidy(s):
 return re.sub(r'\*\*(.*?)\*\*',r'\1',s).replace('`','').strip()
def kind(h):
 h=h.lower()
 if re.search(r'answer|solutions?|marking scheme|उत्तर',h):return 'answers'
 if re.search(r'question|practice|quiz|section [a-z]|प्रश्न',h):return 'questions'
 if 'case study' in h or 'scenario' in h:return 'case'
 if 'source' in h or 'reference' in h:return 'sources'
 return 'notes'
def numbered(s):
 m=re.match(r'^\s*(\d+)[.)]\s+(.*)',s)
 return (m[1],m[2]) if m else (None,re.sub(r'^[-•]\s*','',s))
def marks(s):
 m=re.search(r'\s*\((\d+\s*marks?)\)\s*$',s,re.I)
 return (s[:m.start()].strip(),m[1].upper()) if m else (s,'')
def diagram_ok(d,ss):
 # A known, verified diagram for the built-in Heredity example only.
 return bool(d.get('demo') and 'heredit' in str(d.get('title','')).lower() and any(('Tt × Tt' in ' '.join(ls) or 'TT, Tt, Tt, tt' in ' '.join(ls)) for h,ls in ss))
def chunks(s,n=750):
 return textwrap.wrap(s,width=n,break_long_words=True,break_on_hyphens=False) or ['']

def make_export(d,fmt,title,ss):
 name,ink,accent,paper,card,soft,gold,onaccent=PALETTES.get(d.get('template'),PALETTES['spark'])
 ss=[(tidy(h),[tidy(s) for s in ls]) for h,ls in ss]
 practice=any(kind(h)=='questions' for h,ls in ss)
 label='COMPETENCY / PRACTICE WORKBOOK' if practice else 'VISUAL LEARNING GUIDE'
 diagram=diagram_ok(d,ss)
 spark=d.get('template','spark')=='spark'
 headings=[h for h,ls in ss if kind(h) not in ('sources','answers')][:6]
 hues=['EAE4FF','D6F4E8','FFE6C9','FBE0EC','DDEAFF','FFF1BC']
 buf=io.BytesIO()
 if fmt=='pdf':
  from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,KeepTogether,PageBreak,Flowable
  from reportlab.lib.styles import ParagraphStyle
  from reportlab.lib.colors import HexColor
  from reportlab.lib.pagesizes import A4
  from reportlab.pdfbase import pdfmetrics
  from reportlab.pdfbase.ttfonts import TTFont
  f,b='Helvetica','Helvetica-Bold'
  for reg,bold in [('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),('C:/Windows/Fonts/arial.ttf','C:/Windows/Fonts/arialbd.ttf'),('/System/Library/Fonts/Supplemental/Arial.ttf','/System/Library/Fonts/Supplemental/Arial Bold.ttf')]:
   if Path(reg).exists() and Path(bold).exists():
    pdfmetrics.registerFont(TTFont('VisualRegular',reg));pdfmetrics.registerFont(TTFont('VisualBold',bold));f,b='VisualRegular','VisualBold';break
  c=lambda x:HexColor('#'+x)
  W=A4[0]-76-12
  def P(s,sz=11,color=ink,bold=False,lead=None,align=0):
   return Paragraph(escape(s),ParagraphStyle('v',fontName=b if bold else f,fontSize=sz,leading=lead or sz*1.43,textColor=c(color),alignment=align,splitLongWords=True))
  def T(rows,widths,styles):
   tb=Table(rows,colWidths=widths,hAlign='LEFT');tb.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),12),('RIGHTPADDING',(0,0),(-1,-1),12),('TOPPADDING',(0,0),(-1,-1),10),('BOTTOMPADDING',(0,0),(-1,-1),10)]+styles));return tb
  cover='34226D' if spark else '132F46' if paper!='142438' else '101C30'
  story=[T([[P('STUDYFLOW   /   V5 LEARNING ATLAS',9,'FFFFFF',True)],[P(title,29,'FFFFFF',True,34)],[P(label+'   •   '+name.upper(),9,'FFFFFF',True)]],[W],[('BACKGROUND',(0,0),(-1,-1),c(cover)),('TOPPADDING',(0,0),(-1,0),16),('BOTTOMPADDING',(0,-1),(-1,-1),18),('LINEBELOW',(0,-1),(-1,-1),5,c(gold))]),Spacer(1,19)]
  if spark and headings and not practice:
   class Map(Flowable):
    def __init__(self):super().__init__();self.width=W;self.height=186
    def draw(self):
     cv=self.canv; cv.setFillColor(c('FFFFFF'));cv.roundRect(0,0,W,186,14,fill=1,stroke=0)
     cv.setFillColor(c(accent));cv.setFont(b,10);cv.drawString(15,166,'CHAPTER MAP / YOUR LEARNING ROUTE')
     cx=W/2;cy=88; bw=146;bh=36
     coords=[(12,116),(W-bw-12,116),(12,67),(W-bw-12,67),(12,18),(W-bw-12,18)]
     cv.setStrokeColor(c('B5A7E8'));cv.setLineWidth(1.5)
     for x,y in coords[:len(headings)]:cv.line(cx,cy,x+bw/2,y+bh/2)
     for j,(x,y) in enumerate(coords[:len(headings)]):
      cv.setFillColor(c(hues[j]));cv.roundRect(x,y,bw,bh,8,fill=1,stroke=0)
      pp=P(headings[j][:75],9,ink,True,11,1);_,ph=pp.wrap(bw-12,bh);pp.drawOn(cv,x+6,y+(bh-ph)/2)
     cv.setFillColor(c(accent));cv.roundRect(cx-81,cy-23,162,46,12,fill=1,stroke=0)
     pp=P(title[:85],11,'FFFFFF',True,13,1);_,ph=pp.wrap(148,46);pp.drawOn(cv,cx-74,cy-ph/2)
   story.extend([Map(),Spacer(1,17)])
  prior=False; answers_started=False
  for ix,(h,ls) in enumerate(ss,1):
   k=kind(h)
   if k=='answers' and practice and prior and not answers_started:story.append(PageBreak());answers_started=True
   cap={'answers':'CHECK YOUR WORK','questions':'TEST YOURSELF','case':'READ THE SCENARIO','sources':'REFERENCE LIBRARY','notes':'KEY CONCEPT'}[k]
   header=T([[P(f'{ix:02}',12,onaccent,True,align=1),[P(cap,8,accent,True),P(h,17,ink,True,22)]]],[46,W-46],[('BACKGROUND',(0,0),(0,0),c(accent)),('BACKGROUND',(1,0),(1,0),c(soft)),('TOPPADDING',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),9)])
   if spark and k=='notes' and len(ls)>=2 and all(len(x)<260 for x in ls):
    story.append(header);story.append(Spacer(1,8))
    for j in range(0,len(ls),2):
     row=[]
     for n,line in enumerate(ls[j:j+2],j):
      _,body=numbered(line);row.append([P(f'CONCEPT {n+1:02}',8,accent,True),Spacer(1,5),P(body,10.7,ink,False,15.2)])
     if len(row)==1:
      story.append(T([row],[W],[('BACKGROUND',(0,0),(-1,-1),c(hues[j%6])),('TOPPADDING',(0,0),(-1,-1),14),('BOTTOMPADDING',(0,0),(-1,-1),14)]));story.append(Spacer(1,6));continue
     story.append(T([row],[W/2,W/2],[('BACKGROUND',(0,0),(0,0),c(hues[j%6])),('BACKGROUND',(1,0),(1,0),c(hues[(j+1)%6])),('BOX',(0,0),(0,0),2,c(paper)),('BOX',(1,0),(1,0),2,c(paper)),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),14),('BOTTOMPADDING',(0,0),(-1,-1),14)]));story.append(Spacer(1,6))
    story.append(Spacer(1,12));prior=True;continue
   first=True
   for j,line in enumerate(ls,1):
    num,s=numbered(line); s,score=marks(s) if k=='questions' else (s,'')
    for z,part in enumerate(chunks(s)):
     items=[P(part,10.7,ink,False,15.2)]
     if score and z==0:items=[P(score,8,accent,True),Spacer(1,4)]+items
     badge=(num or str(j).zfill(2)) if z==0 else '↳'
     item=T([[P(badge,10,accent,True,align=1),items]],[46,W-46],[('BACKGROUND',(0,0),(0,0),c(soft)),('BACKGROUND',(1,0),(1,0),c(hues[(j-1)%6] if spark else card)),('LINEBELOW',(0,0),(-1,-1),.65,c(soft)),('LINEAFTER',(0,0),(0,0),1,c(accent))])
     if first:story.append(KeepTogether([header,Spacer(1,7),item]));first=False
     else:story.append(item)
     story.append(Spacer(1,6))
   story.append(Spacer(1,14));prior=True
  if diagram:
   story.append(KeepTogether([T([[P('VISUAL ANSWER   /   F2 PUNNETT SQUARE',11,onaccent,True)]],[W],[('BACKGROUND',(0,0),(-1,-1),c(accent))]),Spacer(1,8),T([[P(x,15,'24334C' if x=='tt' else ink,True,align=1) for x in r] for r in [['Tt × Tt','T','t'],['T','TT','Tt'],['t','Tt','tt']]],[W/3]*3,[('BACKGROUND',(0,0),(-1,0),c(soft)),('BACKGROUND',(0,1),(0,-1),c(soft)),('BACKGROUND',(1,1),(-1,-1),c(card)),('BACKGROUND',(2,2),(2,2),c(gold)),('GRID',(0,0),(-1,-1),.8,c(accent)),('TOPPADDING',(0,0),(-1,-1),11),('BOTTOMPADDING',(0,0),(-1,-1),11)]),Spacer(1,6),P('Genotype ratio 1 : 2 : 1   •   Phenotype ratio 3 tall : 1 dwarf',11,ink,True)]))
  def page(cv,doc):
   w,h=A4;cv.setFillColor(c(paper));cv.rect(0,0,w,h,fill=1,stroke=0);cv.setFillColor(c(accent));cv.rect(0,h-7,w,7,fill=1,stroke=0);cv.setFillColor(c(gold));cv.rect(0,h-7,95,7,fill=1,stroke=0)
   cv.setStrokeColor(c(accent));cv.line(38,39,w-38,39);cv.setFillColor(c(ink));cv.setFont(f,8);cv.drawString(38,25,'STUDYFLOW V5  /  Verify study content with your textbook.');cv.drawRightString(w-38,25,f'{doc.page:02d}')
  SimpleDocTemplate(buf,pagesize=A4,leftMargin=38,rightMargin=38,topMargin=32,bottomMargin=52,title=title).build(story,onFirstPage=page,onLaterPages=page)
 else:
  from pptx import Presentation
  from pptx.util import Inches,Pt
  from pptx.dml.color import RGBColor
  from pptx.enum.shapes import MSO_SHAPE
  from pptx.enum.text import MSO_ANCHOR,PP_ALIGN
  p=Presentation();p.slide_width=Inches(13.333);p.slide_height=Inches(7.5)
  def shape(sl,x,y,w,h,fill,typ=MSO_SHAPE.ROUNDED_RECTANGLE):
   sh=sl.shapes.add_shape(typ,Inches(x),Inches(y),Inches(w),Inches(h));sh.fill.solid();sh.fill.fore_color.rgb=RGBColor.from_string(fill);sh.line.fill.background();return sh
  def box(sl,x,y,w,h,s,sz,color=ink,bold=False,center=False):
   sh=sl.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=sh.text_frame;tf.word_wrap=True;tf.margin_left=tf.margin_right=Inches(.04);tf.margin_top=tf.margin_bottom=Inches(.03);tf.vertical_anchor=MSO_ANCHOR.TOP
   pp=tf.paragraphs[0];pp.text=s;pp.font.name='Arial';pp.font.size=Pt(sz);pp.font.bold=bold;pp.font.color.rgb=RGBColor.from_string(color)
   if center:pp.alignment=PP_ALIGN.CENTER
   return sh
  cover='34226D' if spark else '132F46' if paper!='142438' else '101C30'
  def base(bg=paper):
   sl=p.slides.add_slide(p.slide_layouts[6]);sl.background.fill.solid();sl.background.fill.fore_color.rgb=RGBColor.from_string(bg);shape(sl,0,0,13.333,.12,accent,MSO_SHAPE.RECTANGLE);shape(sl,0,0,2.2,.12,gold,MSO_SHAPE.RECTANGLE)
   box(sl,.55,7.06,10,.25,'STUDYFLOW V5  /  LEARN • PRACTISE • REVISE',9,'FFFFFF' if bg==cover else ink,True);box(sl,12,7.06,.7,.25,f'{len(p.slides):02d}',10,'FFFFFF' if bg==cover else ink,True);return sl
  sl=base(cover);box(sl,.7,.56,10,.35,'STUDYFLOW   /   '+name.upper(),14,'FFFFFF',True)
  shape(sl,9.6,1.5,2.8,2.8,accent,MSO_SHAPE.OVAL);shape(sl,10.1,4.2,1.6,1.6,gold,MSO_SHAPE.OVAL)
  box(sl,.68,1.62,8.7,3.65,title,46 if len(title)<65 else 30 if len(title)<120 else 21,'FFFFFF',True);box(sl,.72,5.75,8.3,.6,label,16,'FFFFFF',True)
  if spark and headings and not practice:
   from pptx.enum.shapes import MSO_CONNECTOR
   sl=base();box(sl,.65,.48,12,.4,'VISUAL OVERVIEW  /  LEARNING ROUTE',13,accent,True);box(sl,.65,.95,12,.8,'Your chapter at a glance',34,ink,True)
   pos=[(.75,2.15),(9.0,2.15),(.75,3.65),(9.0,3.65),(.75,5.15),(9.0,5.15)]
   for x,y in pos[:len(headings)]:
    line=sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Inches(6.67),Inches(4.2),Inches(x+1.8),Inches(y+.56));line.line.color.rgb=RGBColor.from_string('B5A7E8');line.line.width=Pt(2)
   for j,(x,y) in enumerate(pos[:len(headings)]):
    shape(sl,x,y,3.6,1.12,hues[j]);box(sl,x+.16,y+.20,3.28,.8,headings[j][:75],19,ink,True,True)
   shape(sl,4.75,3.48,3.83,1.44,accent);box(sl,4.9,3.76,3.53,1.05,title[:80],21,'FFFFFF',True,True)
  for ix,(h,ls) in enumerate(ss,1):
   k=kind(h); parts=[]
   for j,line in enumerate(ls,1):
    n,s=numbered(line);s,score=marks(s) if k=='questions' else (s,'')
    for zz,part in enumerate(chunks(s,190)):parts.append((n or str(j).zfill(2) if zz==0 else '→',part,score if zz==0 else ''))
   for offset in range(0,len(parts),2):
    batch=parts[offset:offset+2];sl=base();cap={'answers':'CHECK YOUR WORK','questions':'TEST YOURSELF','case':'READ THE SCENARIO','sources':'REFERENCE LIBRARY','notes':'KEY CONCEPT'}[k]
    box(sl,.65,.48,12,.32,f'{ix:02d}   /   {cap}',13,accent,True)
    heading=h+(' (continued)' if offset else '');box(sl,.65,.95,12,1.02,heading,32 if len(heading)<75 else 21,ink,True)
    if len(batch)==1: positions=[(.72,2.05,11.88,4.6)]
    else:positions=[(.72,2.05,5.76,4.6),(6.84,2.05,5.76,4.6)]
    for (n,s,score),(x,y,w,hh) in zip(batch,positions):
     shape(sl,x,y,w,hh,hues[(offset+batch.index((n,s,score)))%6] if spark else card);shape(sl,x,y,.11,hh,accent,MSO_SHAPE.RECTANGLE);shape(sl,x+.26,y+.25,.78,.65,accent);box(sl,x+.30,y+.40,.69,.35,n,16,onaccent,True,True)
     if score:shape(sl,x+w-1.65,y+.28,1.35,.54,gold);box(sl,x+w-1.61,y+.39,1.26,.3,score,11,'24334C',True,True)
     box(sl,x+.31,y+1.05,w-.62,hh-1.18,s,23 if len(s)<115 else 19,ink,False)
  if diagram:
   sl=base();box(sl,.65,.45,12,.35,'VISUAL ANSWER   /   MENDELIAN INHERITANCE',13,accent,True);box(sl,.65,.93,12,.8,'F2 Punnett square',34,ink,True)
   for i,r in enumerate([['Tt × Tt','T','t'],['T','TT','Tt'],['t','Tt','tt']]):
    for j,s in enumerate(r):
     x=.8+j*1.75;y=2+i*1.35;cl=gold if (i,j)==(2,2) else soft if i==0 or j==0 else card
     shape(sl,x,y,1.61,1.18,cl);box(sl,x+.08,y+.35,1.45,.55,s,24,'24334C' if cl==gold else ink,True,True)
   shape(sl,6.6,2,5.9,3.88,soft);box(sl,6.95,2.3,5.15,.55,'Genotype ratio',21,ink,True);box(sl,6.95,2.93,5.15,.8,'1 : 2 : 1',34,accent,True);box(sl,6.95,4.02,5.15,.55,'Phenotype ratio',21,ink,True);box(sl,6.95,4.65,5.15,.9,'3 tall : 1 dwarf',28,ink,True)
  p.save(buf)
 return buf.getvalue()

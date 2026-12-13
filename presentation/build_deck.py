from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.dml import MSO_THEME_COLOR

OUT = 'presentation/Company_Final_Presentation.pptx'
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# Palette
INK = '193B2E'
GREEN = '315E43'
MOSS = '77945E'
LIME = 'D2E5A1'
PALE = 'ECF2E6'
CREAM = 'F8F8F1'
WHITE = 'FFFFFF'
MUTED = '6F7D72'
LINE = 'DCE4D8'
ORANGE = 'D97952'
GOLD = 'D7B454'
LIGHT = 'F0F3EB'


def rgb(hexv):
    return RGBColor.from_string(hexv)


def add_bg(slide, color=CREAM):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    shape.fill.solid(); shape.fill.fore_color.rgb = rgb(color)
    shape.line.fill.background()
    # keep background at back
    slide.shapes._spTree.remove(shape._element)
    slide.shapes._spTree.insert(2, shape._element)


def add_text(slide, x, y, w, h, text, size=16, color=INK, bold=False, font='Aptos', align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, italic=False, margin=0.02):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear(); tf.word_wrap = True
    tf.margin_left = Inches(margin); tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin); tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]; p.alignment = align
    run = p.add_run(); run.text = text
    run.font.name = font; run.font.size = Pt(size); run.font.bold = bold; run.font.italic = italic; run.font.color.rgb = rgb(color)
    return box


def add_rich_lines(slide, x, y, w, h, lines, size=14, color=INK, bullet=False, spacing=8):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame; tf.clear(); tf.word_wrap = True
    tf.margin_left = Inches(.04); tf.margin_right = Inches(.04); tf.margin_top = Inches(.03); tf.margin_bottom = Inches(.03)
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = ('•  ' if bullet else '') + line
        p.font.name = 'Aptos'; p.font.size = Pt(size); p.font.color.rgb = rgb(color)
        p.space_after = Pt(spacing)
    return box


def rect(slide, x, y, w, h, fill, line=None, radius=False):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid(); shape.fill.fore_color.rgb = rgb(fill)
    if line:
        shape.line.color.rgb = rgb(line); shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    if radius:
        try: shape.adjustments[0] = 0.08
        except Exception: pass
    return shape


def line(slide, x1, y1, x2, y2, color=LINE, width=1.4, arrow=False):
    shape = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    shape.line.color.rgb = rgb(color); shape.line.width = Pt(width)
    if arrow:
        try: shape.line.end_arrowhead = True
        except Exception: pass
    return shape


def header(slide, section, number, title=None, subtitle=None):
    add_text(slide, .55, .25, 4, .24, '✳  PANTRYMADE  /  ' + section.upper(), 9, MOSS, True)
    add_text(slide, 12.15, .25, .6, .24, f'{number:02d}', 9, MOSS, True, align=PP_ALIGN.RIGHT)
    if title:
        add_text(slide, .55, .66, 12.1, .55, title, 27, INK, True, font='Aptos Display')
    if subtitle:
        add_text(slide, .58, 1.28, 11.9, .42, subtitle, 11, MUTED)


def pill(slide, x, y, w, text, fill=PALE, color=GREEN):
    rect(slide, x, y, w, .3, fill, radius=True)
    add_text(slide, x+.06, y+.025, w-.12, .23, text, 8, color, True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

# Slide 1: Cover
slide = prs.slides.add_slide(prs.slide_layouts[6]); add_bg(slide, INK)
# decorative circles
for x,y,d,c in [(9.15,.75,2.0,GREEN),(10.15,2.1,1.55,MOSS),(8.1,3.4,1.05,ORANGE),(10.8,4.5,.75,GOLD)]:
    sh=slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d)); sh.fill.solid(); sh.fill.fore_color.rgb=rgb(c); sh.line.fill.background()
add_text(slide, .8, .65, 6, .35, '✳  AI-NATIVE COMPANY LAB  /  FALL 2026', 10, LIME, True)
add_text(slide, .8, 1.55, 7.6, 1.55, '[COMPANY NAME TBD]', 36, WHITE, True, font='Aptos Display')
add_text(slide, .82, 3.08, 6.8, .72, 'Pantry Recipe Finder', 28, LIME, True, font='Aptos Display')
add_text(slide, .84, 4.02, 6.4, 1.0, 'Turn what is in your kitchen\ninto recipe ideas that fit.', 22, WHITE, False, font='Aptos Display')
pill(slide, .84, 5.48, 2.65, 'PRODUCT + COMPANY AI HUB', fill='315E43', color='FFFFFF')
add_text(slide, .85, 6.65, 5, .3, 'Founder 1  ·  Founder 2  ·  Founder 3', 10, 'D5E2D4')
add_text(slide, 9.15, 6.62, 3.2, .3, 'DECEMBER 17, 2026', 10, LIME, True, align=PP_ALIGN.RIGHT)

# Slide 2: problem
slide = prs.slides.add_slide(prs.slide_layouts[6]); add_bg(slide, CREAM); header(slide,'The problem',2,'The dinner decision starts in the kitchen.','Our starting point is a customer problem hypothesis, not a validated market finding.')
rect(slide,.65,2.0,5.55,4.55,WHITE,LINE,True)
add_text(slide,.98,2.35,4.7,.35,'THE MOMENT WE WANT TO FIX',9,MOSS,True)
add_text(slide,.98,2.95,4.65,1.55,'“I have ingredients.\nWhat can I actually make?”',27,INK,True,font='Aptos Display')
add_rich_lines(slide,.98,4.8,4.7,1.35,[
    'Generic recipes often ask for extra groceries.',
    'Dietary preferences can make search results harder to use.',
    'Ingredients already at home may go unused.'
],12,MUTED,bullet=True,spacing=9)
rect(slide,6.5,2.0,6.15,4.55,PALE,None,True)
add_text(slide,6.88,2.35,5.2,.35,'INITIAL CUSTOMER HYPOTHESIS',9,MOSS,True)
add_text(slide,6.88,2.92,5.15,.82,'Students and budget-conscious\nhome cooks',23,INK,True,font='Aptos Display')
add_text(slide,6.9,4.0,5.15,.82,'People who cook at home and want to use ingredients they already have, without searching through recipes that do not fit their preferences.',14,MUTED)
pill(slide,6.9,5.3,1.65,'UNVALIDATED',fill='F9E8DF',color='A65A36')
add_text(slide,6.9,5.8,5.15,.48,'Validation requires real customer conversations and a test of current behaviour.',11,INK,True)

# Slide 3: product
slide = prs.slides.add_slide(prs.slide_layouts[6]); add_bg(slide, WHITE); header(slide,'The product',3,'A pantry-first recipe flow.','One simple job: turn an ingredient list and selected restrictions into practical recipe ideas.')
steps=[('01','ENTER','Ingredients at home'),('02','FILTER','Diet preferences and exclusions'),('03','MATCH','Recipes ranked by pantry fit'),('04','COOK','Missing items and clear steps')]
for i,(n,t,desc) in enumerate(steps):
    x=.7+i*2.0
    rect(slide,x,2.0,1.78,1.5,CREAM,LINE,True)
    add_text(slide,x+.14,2.15,.4,.25,n,9,MOSS,True)
    add_text(slide,x+.14,2.55,1.48,.3,t,12,INK,True)
    add_text(slide,x+.14,2.95,1.48,.45,desc,10,MUTED)
    if i<3: line(slide,x+1.79,2.75,x+1.97,2.75,MOSS,1.6,True)
# Faux UI panels
rect(slide,.7,4.0,5.45,2.4,PALE,None,True)
add_text(slide,1.0,4.28,4.7,.27,'YOUR PANTRY',9,MOSS,True)
for i,t in enumerate(['chickpeas','spinach','tomato','onion','rice']): pill(slide,1.0+(i%3)*1.35,4.72+(i//3)*.55,1.18,t,fill=WHITE,color=GREEN)
add_text(slide,1.0,5.86,4.7,.3,'Selected: vegan  ·  dairy-free',10,GREEN,True)
rect(slide,6.5,4.0,6.15,2.4,CREAM,LINE,True)
add_text(slide,6.85,4.27,4.7,.27,'TOP MATCH',9,MOSS,True)
add_text(slide,6.85,4.68,4.5,.35,'Chickpea and Spinach Curry',17,INK,True,font='Aptos Display')
pill(slide,11.15,4.67,1.05,'83% MATCH',fill='DDEBCF',color=GREEN)
add_text(slide,6.86,5.25,5.4,.3,'25 min     ·     2 servings     ·     Vegan',10,MUTED)
add_text(slide,6.86,5.67,5.3,.48,'Have: chickpeas, spinach, tomato, onion\nNeed: curry powder, garlic',10,GREEN)

# Slide 4: MVP and safety
slide = prs.slides.add_slide(prs.slide_layouts[6]); add_bg(slide, CREAM); header(slide,'MVP scope',4,'Small enough to use. Clear about its limits.','The current version prioritizes a working core workflow over advanced personalization features.')
rect(slide,.7,2.0,5.85,4.5,WHITE,LINE,True)
add_text(slide,1.05,2.35,4.9,.3,'IN THE MVP',10,MOSS,True)
add_rich_lines(slide,1.05,2.9,5.0,3.2,[
    'Ingredient entry with common-name matching.',
    'Vegetarian, vegan, pescatarian, gluten-free, dairy-free, egg-free and nut-free tags.',
    'Allergen and ingredient exclusion filters.',
    'Ranked matches, missing ingredients, prep time and steps.',
    'No user account; pantry input is not stored.'
],12,INK,bullet=True,spacing=10)
rect(slide,6.8,2.0,5.85,4.5,PALE,None,True)
add_text(slide,7.15,2.35,4.9,.3,'NOT IN THE MVP',10,MOSS,True)
add_rich_lines(slide,7.15,2.9,5.0,1.7,[
    'Barcode scanning, grocery ordering or payments.',
    'Medical nutrition advice or certified halal/kosher status.',
    'Saved profiles, meal plans or LLM-generated recipes.'
],12,INK,bullet=True,spacing=10)
rect(slide,7.15,5.0,5.0,1.12,'FFF4ED',None,True)
add_text(slide,7.38,5.2,4.55,.7,'Allergy filters are informational, not a safety guarantee. Users must check labels, substitutions and cross-contact.',11,'9A5738',True)

# Slide 5: customer discovery
slide = prs.slides.add_slide(prs.slide_layouts[6]); add_bg(slide, WHITE); header(slide,'Customer discovery',5,'Find out what people do today.','Interview people who cook at home before deciding which additional features are worth building.')
rect(slide,.7,2.0,5.55,4.55,CREAM,LINE,True)
add_text(slide,1.05,2.35,4.7,.3,'DISCOVERY QUESTIONS',10,MOSS,True)
add_rich_lines(slide,1.05,2.85,4.75,3.3,[
    'When did you last have ingredients but not know what to cook?',
    'How did you decide what to make?',
    'How often does this happen?',
    'What tools or workarounds do you use now?',
    'What makes a recipe result trustworthy?'
],12,INK,bullet=True,spacing=10)
rect(slide,6.6,2.0,6.05,4.55,PALE,None,True)
add_text(slide,6.98,2.35,5.0,.3,'EVIDENCE STATUS',10,MOSS,True)
add_text(slide,6.98,2.92,4.9,.72,'[Add actual interview count]',22,INK,True,font='Aptos Display')
add_text(slide,7.0,3.8,4.95,1.0,'Record anonymized behaviour, frequency, current workaround, objections and what would make someone return next week.',12,MUTED)
pill(slide,7.0,5.28,1.95,'DO NOT INVENT RESULTS',fill='F9E8DF',color='A65A36')
add_text(slide,7.0,5.82,5.0,.42,'Replace this slide with actual evidence before presenting.',10,INK,True)

# Slide 6: positioning and business model
slide = prs.slides.add_slide(prs.slide_layouts[6]); add_bg(slide, CREAM); header(slide,'Business model',6,'Lead with the job, then test willingness to pay.','Positioning, pricing and costs remain hypotheses until customers and deployment provide evidence.')
rect(slide,.7,2.0,3.75,4.5,WHITE,LINE,True)
add_text(slide,1.0,2.35,3.0,.3,'POSITIONING',10,MOSS,True)
add_text(slide,1.0,2.92,3.0,1.05,'Pantry-based\nrecipe discovery',21,INK,True,font='Aptos Display')
add_text(slide,1.0,4.22,3.0,1.35,'Ingredient-first suggestions, clear diet filters and a transparent missing-ingredient list.',12,MUTED)
rect(slide,4.75,2.0,3.75,4.5,PALE,None,True)
add_text(slide,5.05,2.35,3.0,.3,'MODEL HYPOTHESIS',10,MOSS,True)
add_text(slide,5.05,2.92,3.0,.68,'Free core',23,INK,True,font='Aptos Display')
add_text(slide,5.05,3.72,3.0,1.75,'Possible premium tier: saved pantry lists, meal plans or household profiles, only if repeat use supports it.',12,MUTED)
pill(slide,5.05,5.65,1.55,'PRICE TBD',fill=WHITE,color=GREEN)
rect(slide,8.8,2.0,3.85,4.5,WHITE,LINE,True)
add_text(slide,9.12,2.35,3.0,.3,'UNIT ECONOMICS',10,MOSS,True)
add_text(slide,9.12,2.92,3.0,.62,'Contribution =',18,INK,True,font='Aptos Display')
add_text(slide,9.12,3.65,3.0,1.05,'Price − variable serving cost − payment fees',17,GREEN,True)
add_text(slide,9.12,5.0,3.0,.72,'Measure hosting and API costs after deployment. Current MVP uses no paid model API.',10,MUTED)

# Slide 7: architecture
slide = prs.slides.add_slide(prs.slide_layouts[6]); add_bg(slide, WHITE); header(slide,'Company AI Hub',7,'One source of truth for context and work.','Different founders and different AI clients call the same API and read the same approved records.')
# top clients
rect(slide,.85,1.95,3.0,.82,PALE,None,True); add_text(slide,1.05,2.14,2.6,.34,'AI client A  /  Founder 1',13,GREEN,True,align=PP_ALIGN.CENTER)
rect(slide,9.45,1.95,3.0,.82,PALE,None,True); add_text(slide,9.65,2.14,2.6,.34,'AI client B  /  Founder 2',13,GREEN,True,align=PP_ALIGN.CENTER)
rect(slide,4.85,1.95,3.6,.82,GREEN,None,True); add_text(slide,5.15,2.14,3.0,.34,'Shared REST API + OpenAPI',13,WHITE,True,align=PP_ALIGN.CENTER)
line(slide,3.85,2.36,4.85,2.36,MOSS,1.8,True); line(slide,9.45,2.36,8.45,2.36,MOSS,1.8,True)
# capabilities row
capabilities=[('Context','Approved company facts'),('Memory','Source + owner + status'),('Decisions','Proposal → approval'),('Tasks','Assign → handoff → update'),('Events','Trace every change')]
for i,(a,b) in enumerate(capabilities):
    x=.65+i*2.52
    rect(slide,x,3.45,2.22,1.35,CREAM,LINE,True)
    add_text(slide,x+.12,3.67,1.95,.3,a,13,INK,True,align=PP_ALIGN.CENTER)
    add_text(slide,x+.12,4.08,1.95,.48,b,9,MUTED,align=PP_ALIGN.CENTER)
    line(slide,6.65,2.78,6.65,3.28,MOSS,1.5,True)
# bottom db and agents
rect(slide,1.05,5.4,4.9,.88,PALE,None,True); add_text(slide,1.3,5.63,4.4,.35,'Knowledge Agent  ·  Operations Agent',13,GREEN,True,align=PP_ALIGN.CENTER)
rect(slide,7.35,5.4,4.9,.88,'E6EDE2',None,True); add_text(slide,7.6,5.63,4.4,.35,'SQLite persistence  ·  Append-only event log',12,GREEN,True,align=PP_ALIGN.CENTER)
line(slide,6.65,4.8,3.5,5.4,MOSS,1.3,True); line(slide,6.65,4.8,9.8,5.4,MOSS,1.3,True)
add_text(slide,.85,6.62,11.7,.3,'Two-founder context approval  ·  Second-founder memory approval  ·  Bearer-token write control',9,MUTED,True,align=PP_ALIGN.CENTER)

# Slide 8: agents & governance
slide = prs.slides.add_slide(prs.slide_layouts[6]); add_bg(slide, CREAM); header(slide,'Shared agents',8,'Agents move work. Founders keep the decisions.','The hub separates proposals from approved knowledge and records the person who approved a change.')
rect(slide,.75,2.0,3.75,4.45,WHITE,LINE,True)
add_text(slide,1.08,2.35,3.0,.3,'KNOWLEDGE AGENT',10,MOSS,True)
add_text(slide,1.08,2.9,3.05,.62,'Retrieve, don’t invent.',19,INK,True,font='Aptos Display')
add_rich_lines(slide,1.08,3.75,3.0,2.2,['Reads approved context, memory and decisions.','Returns provenance and open questions.','Never promotes a pending proposal to fact.'],11,MUTED,bullet=True,spacing=10)
rect(slide,4.8,2.0,3.75,4.45,PALE,None,True)
add_text(slide,5.12,2.35,3.0,.3,'OPERATIONS AGENT',10,MOSS,True)
add_text(slide,5.12,2.9,3.05,.62,'Move routine work.',19,INK,True,font='Aptos Display')
add_rich_lines(slide,5.12,3.75,3.0,2.2,['Summarizes standups and blockers.','Creates follow-up tasks from action items.','Drafts reports for human review.'],11,MUTED,bullet=True,spacing=10)
rect(slide,8.85,2.0,3.75,4.45,INK,None,True)
add_text(slide,9.18,2.35,3.0,.3,'HUMAN GOVERNANCE',10,LIME,True)
add_text(slide,9.18,2.9,3.05,.62,'Approve what matters.',19,WHITE,True,font='Aptos Display')
add_rich_lines(slide,9.18,3.75,3.0,2.2,['Founders own strategy, pricing and product direction.','A different founder approves proposed memory and decisions.','No routine task needs a full-team vote.'],11,'E0E9E0',bullet=True,spacing=10)

# Slide 9: workflow evidence
slide = prs.slides.add_slide(prs.slide_layouts[6]); add_bg(slide, WHITE); header(slide,'Collaboration workflow',9,'Trace one real insight through the company.','Use this flow in the final demo. Replace every bracketed placeholder with real project IDs and artifacts.')
workflow=[('1','CUSTOMER','[Interview / test ID]'),('2','MEMORY','[Proposed entry ID]'),('3','APPROVAL','[Founder + date]'),('4','PRODUCT','[Task / commit ID]'),('5','OPERATIONS','[Task status / owner]'),('6','OUTCOME','[Test result / learning]')]
for i,(n,title,sub) in enumerate(workflow):
    x=.58+i*2.12
    fill=PALE if i%2==0 else CREAM
    rect(slide,x,2.55,1.86,2.0,fill,LINE,True)
    add_text(slide,x+.12,2.75,.35,.28,n,10,MOSS,True)
    add_text(slide,x+.12,3.2,1.62,.32,title,11,INK,True,align=PP_ALIGN.CENTER)
    add_text(slide,x+.12,3.7,1.62,.55,sub,9,MUTED,align=PP_ALIGN.CENTER)
    if i<5: line(slide,x+1.87,3.55,x+2.08,3.55,MOSS,1.5,True)
rect(slide,1.0,5.05,11.3,1.0,'FFF3EA',None,True)
add_text(slide,1.3,5.3,10.7,.46,'Evidence must come from actual work: person-to-person decision, person → AI → person handoff, and cross-functional impact.',12,'9A5738',True,align=PP_ALIGN.CENTER)

# Slide 10: roles / operating model
slide = prs.slides.add_slide(prs.slide_layouts[6]); add_bg(slide, CREAM); header(slide,'Operating model',10,'Three founders. Four functions. One shared rhythm.','The proposed role allocation must be confirmed by the actual founders before the presentation.')
roles=[('FOUNDER 1','Product & Engineering','Requirements · MVP · Testing · Deployment'),('FOUNDER 2','Customers & Marketing','Interviews · Positioning · Acquisition test'),('FOUNDER 3','Strategy, Finance & Operations','Business model · Pricing · Task coordination')]
for i,(f,role,work) in enumerate(roles):
    x=.75+i*4.15
    rect(slide,x,2.05,3.75,2.0,WHITE,LINE,True)
    add_text(slide,x+.25,2.32,3.15,.25,f,9,MOSS,True)
    add_text(slide,x+.25,2.78,3.15,.4,role,16,INK,True,font='Aptos Display')
    add_text(slide,x+.25,3.38,3.15,.48,work,10,MUTED)
rect(slide,.75,4.55,11.95,1.65,PALE,None,True)
for i,(title,desc) in enumerate([('DAILY','Written standup · 3–5 min'),('WEEKLY','Founders meeting · 30–45 min'),('ALL WEEK','Tasks, handoffs and shared memory'),('WEEKLY REVIEW','Approve report and update priorities')]):
    x=1.0+i*2.93
    add_text(slide,x,4.9,2.5,.25,title,9,MOSS,True,align=PP_ALIGN.CENTER)
    add_text(slide,x,5.35,2.5,.48,desc,10,INK,True,align=PP_ALIGN.CENTER)
add_text(slide,1.0,6.55,11.4,.28,'Every founder contributes to the product, the AI Hub and work outside their primary function.',10,MUTED,True,align=PP_ALIGN.CENTER)

# Slide 11: decisions / final takeaways
slide = prs.slides.add_slide(prs.slide_layouts[6]); add_bg(slide, INK)
add_text(slide,.7,.45,4,.28,'✳  WHAT WE LEARNED  /  NEXT DECISION',9,LIME,True)
add_text(slide,.7,1.1,11.8,.72,'The project is a system, not just an app.',28,WHITE,True,font='Aptos Display')
add_text(slide,.72,2.0,11.4,.45,'Close with one real founder decision and its evidence. Do not leave the placeholders in the final presentation.',12,'D8E5D8')
# three fill-in panels
for i,(label,placeholder) in enumerate([
    ('DECISION','[What did the founders decide?]'),
    ('ALTERNATIVES + EVIDENCE','[What options and evidence shaped it?]'),
    ('LEARNING','[What changed in the product or company?]')
]):
    x=.75+i*4.15
    rect(slide,x,3.0,3.72,1.8,'315E43',None,True)
    add_text(slide,x+.24,3.25,3.15,.25,label,9,LIME,True)
    add_text(slide,x+.24,3.75,3.15,.7,placeholder,14,WHITE,True,font='Aptos Display')
add_text(slide,.78,5.45,11.4,.65,'Next: deploy the MVP, connect two AI clients to the same hub, capture real handoffs, and use customer evidence to decide what to build next.',13,WHITE,False)
add_text(slide,.78,6.75,11.5,.25,'[COMPANY NAME TBD]  ·  Pantry Recipe Finder  ·  MGT 4803-D  ·  Dec 17, 2026',9,LIME,True)

prs.save(OUT)
print(OUT)

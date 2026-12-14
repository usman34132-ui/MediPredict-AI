import streamlit as st
import pandas as pd
import joblib
from html import escape
from pathlib import Path

from io import BytesIO
from uuid import uuid4
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from datetime import datetime, timezone
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4

def prediction_pdf(name, model_name, score, pred, values, patient, assessments=None):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=42, leftMargin=42, topMargin=36, bottomMargin=42)
    styles = getSampleStyleSheet()
    navy = colors.HexColor('#10243c')
    teal = colors.HexColor('#087e83')
    accent = colors.HexColor('#b91c1c') if pred == 1 else teal
    styles.add(ParagraphStyle(name='Brand', fontSize=23, leading=29, textColor=colors.white, fontName='Helvetica-Bold'))
    styles.add(ParagraphStyle(name='White', fontSize=10, leading=15, textColor=colors.white))
    styles.add(ParagraphStyle(name='Score', fontSize=32, leading=38, textColor=accent, fontName='Helvetica-Bold'))
    styles.add(ParagraphStyle(name='Section', fontSize=13, leading=18, textColor=navy, fontName='Helvetica-Bold', spaceBefore=10, spaceAfter=7))
    def para(value, style='BodyText'):
        return Paragraph(escape(str(value)), styles[style])
    header = Table([[para('Khawaja Ki LAB (KKL)', 'Brand')], [para('MediPredict AI', 'White')], [para('HEALTH INTELLIGENCE LAB | RESEARCH PREDICTION REPORT', 'White')]], colWidths=[511])
    header.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),navy),('LEFTPADDING',(0,0),(-1,-1),16),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8)]))
    pct = min(100,max(0,score*100))
    status = 'Positive dataset class' if pred == 1 else 'Negative dataset class'
    bar = Table([['','']], colWidths=[max(0.01,511*pct/100),max(0.01,511*(1-pct/100))], rowHeights=[8])
    bar.setStyle(TableStyle([('BACKGROUND',(0,0),(0,0),accent),('BACKGROUND',(1,0),(1,0),colors.HexColor('#e2e8f0'))]))
    story = [header, Spacer(1,15), para(name+' Prediction Report','Title'), para('Generated: '+datetime.now(timezone.utc).strftime('%d %b %Y, %H:%M UTC')), Spacer(1,10), para(f'{pct:.1f}%','Score'), para('Uncalibrated model score (not clinical probability)'), Spacer(1,8), bar, Spacer(1,10), para(f'{status} | Class {pred}','Section'), para('Selected model: '+str(model_name)), para('Entered input values','Section')]
    qr = QrCodeWidget('https://medipredict-ai-bsd-030.streamlit.app/')
    x1,y1,x2,y2 = qr.getBounds()
    size = 76
    drawing = Drawing(size,size,transform=[size/(x2-x1),0,0,size/(y2-y1),0,0])
    drawing.add(qr)
    info = [[para(k),para(v)] for k,v in patient.items()]
    details = Table(info,colWidths=[125,275])
    details.setStyle(TableStyle([('ROWBACKGROUNDS',(0,0),(-1,-1),[colors.HexColor('#f1f5f9'),colors.white]),('VALIGN',(0,0),(-1,-1),'TOP')]))
    patient_block = Table([[details,drawing],[para('Academic demonstration only'),para('Open website')]],colWidths=[410,101])
    patient_block.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP')]))
    story[2:2] = [para('Patient information','Section'),patient_block,Spacer(1,8)]
    pairs = list(values.items())
    rows = []
    for i in range(0,len(pairs),2):
        row=[]
        for k,v in pairs[i:i+2]: row.extend([para(k),para(v)])
        if len(row)==2: row.extend(['',''])
        rows.append(row)
    if rows:
        t=Table(rows,colWidths=[170,85,170,86]); t.setStyle(TableStyle([('ROWBACKGROUNDS',(0,0),(-1,-1),[colors.HexColor('#f1f5f9'),colors.white]),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),5)])); story.append(t)
    story.extend([para('Research disclaimer','Section'),para('For academic research only. This output is not a medical diagnosis or a clinically validated probability. Neither predicted class rules disease in or out.'),Spacer(1,12),para('Project By Safi Ur Rehman | BSD-030 | 5th Semester','Section')])
    if assessments:
        for item in assessments:
            story.extend([PageBreak(), header, para(item["name"]+" — assessment", "Title"), para("Model: "+str(item["model"])), para(f'Class {item["pred"]} | Uncalibrated score {item["score"]:.1%}'), para("Entered inputs", "Section"), Table([[para(k),para(v)] for k,v in item["values"].items()], colWidths=[255,256]), para("Research only — not a diagnosis.")])
    doc.build(story)
    return buffer.getvalue()

st.set_page_config(page_title='MediPredict AI', page_icon='🩺', layout='wide')
ROOT = Path(__file__).parent
st.markdown("""<style>
.stApp {background:#f2f6fb;color:#14243b} .block-container {max-width:1440px;padding-top:2rem;padding-bottom:3rem}
[data-testid="stSidebar"] {background:#10243c} [data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3,[data-testid="stSidebar"] p,[data-testid="stSidebar"] label,[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {color:#eaf3ff!important}
[data-testid="stSidebar"] [data-baseweb="select"] {color:#14243b} [data-testid="stSidebar"] hr {border-color:#38516b}
.hero {position:relative;overflow:hidden;background:linear-gradient(115deg,#10243c 0%,#16486a 65%,#087e83 100%);color:#fff;padding:42px;border-radius:24px;margin-bottom:24px;box-shadow:0 12px 30px #10243c22}
.hero h1 {font-size:clamp(32px,5vw,58px);color:white;letter-spacing:-2px;margin:12px 0;line-height:1.08} .hero p {color:#d3e8f5;max-width:720px;font-size:17px;line-height:1.6} .eyebrow {font-size:12px;font-weight:700;letter-spacing:2px;color:#80f1dc} .credit {font-size:13px;color:#d3e8f5;margin-top:24px;border-top:1px solid #ffffff30;padding-top:16px}
[data-testid="stMetric"] {background:white;border:1px solid #dce6ef;border-radius:18px;padding:20px;box-shadow:0 5px 16px #10243c08} [data-testid="stMetricValue"] {color:#087e83;font-weight:750} [data-testid="stMetricLabel"] {color:#52667b}
.tile {background:white;border:1px solid #dce6ef;border-radius:18px;padding:24px;min-height:180px;margin:6px 0 12px;box-shadow:0 5px 16px #10243c08} .tile h3 {color:#10243c;margin:8px 0;font-size:22px} .tile p {color:#52667b;font-size:15px;line-height:1.5} .tag {color:#087e83;font-weight:700;font-size:12px;letter-spacing:1px}
.stButton button,.stFormSubmitButton button {background:#087e83;color:white;border:0;border-radius:12px;font-weight:700;padding:10px 20px} .stButton button:hover,.stFormSubmitButton button:hover {background:#06666c;color:white} [data-testid="stForm"] {background:white;border:1px solid #dce6ef;border-radius:20px;padding:24px} [data-testid="stImage"] {background:white;border-radius:16px;padding:12px;border:1px solid #dce6ef} h2,h3 {color:#10243c} .footer {border-top:1px solid #dce6ef;margin-top:40px;padding:24px 0;color:#52667b;font-size:13px} .sidebrand {font-size:24px;font-weight:800;color:#fff;letter-spacing:-1px} .sidecaption {color:#8db5d2;font-size:12px;letter-spacing:1px}
@media(max-width:700px){.hero{padding:24px}.block-container{padding-top:1rem}.tile{min-height:0}}
</style>""", unsafe_allow_html=True)
with st.sidebar:
    st.markdown('<div class="sidebrand">✚ MediPredict AI</div>',unsafe_allow_html=True)
    dark=st.toggle('Dark mode')
    name=st.selectbox('Disease module',['Diabetes','Heart Disease','Stroke'])
    page=st.radio('Workspace',['Overview','Patient Registration','Prediction','Multi-Disease Assessment','Prediction History','Dataset Explorer','Model performance','EDA gallery','Explainability','How It Works','About Us','FAQs','Contact Us','System Status'])
    st.divider()
    st.markdown('**Project by Safi Ur Rehman**  \nBSD-030 · 5th Semester')
if dark:
    st.markdown("""<style>.stApp,.stApp header{background:#101b2c;color:#e5edf7}.stApp [data-testid="stMain"] h1,.stApp [data-testid="stMain"] h2,.stApp [data-testid="stMain"] h3,.stApp [data-testid="stMain"] label,.stApp [data-testid="stMain"] p{color:#dce9f7}.tile,[data-testid="stMetric"],[data-testid="stForm"]{background:#1b2b40;border-color:#39516b}.tile h3,.tile p{color:#e5edf7!important}.hero p{color:#d3e8f5!important}</style>""",unsafe_allow_html=True)
if 'patient' not in st.session_state: st.session_state.patient={}
if 'history' not in st.session_state: st.session_state.history=[]
key = {'Diabetes':'diabetes','Heart Disease':'heart','Stroke':'stroke'}[name]
st.markdown(f'''<div class="hero"><div class="eyebrow">MEDIPREDICT AI &nbsp; / &nbsp; {page.upper()}</div><h1>{'Data-driven health intelligence.' if page=='Overview' else (name+' · '+page if page in ['Prediction','Model performance','EDA gallery','Explainability'] else page)}</h1><p>Explore machine learning for disease classification through three research modules, comparative analytics and interpretable model insights.</p><div class="credit">PROJECT BY <b>Safi Ur Rehman</b> &nbsp; · &nbsp; BSD-030 &nbsp; · &nbsp; 5th Semester</div></div>''',unsafe_allow_html=True)
st.caption('Research prototype only • Not a diagnosis or clinical risk estimate • Use fictional patient details only; no clinical records.')
folder = ROOT/'results'/key
@st.cache_resource
def load(k):
    return joblib.load(ROOT/'models'/f'{k}_model.pkl'), joblib.load(ROOT/'models'/f'{k}_metadata.pkl')

def engineer(x,k):
    x=x.copy()
    if k=='diabetes':
        x['BMI_Age_Interaction']=x.BMI*x.Age
        x['Cardiovascular_Factors']=x.HighBP+x.HighChol+x.HeartDiseaseorAttack+x.Stroke
        x['Lifestyle_Factors']=x.Smoker+1-x.PhysActivity+1-x.Fruits+1-x.Veggies
    elif k=='heart':
        x['Health_Burden']=x.PhysicalHealth+x.MentalHealth
        x['BMI_Sleep_Interaction']=x.BMI*x.SleepTime
    else:
        x['Age_Glucose_Interaction']=x.age*x.avg_glucose_level
        x['Cardiovascular_Factors']=x.hypertension+x.heart_disease
    return x

categories={'Smoking':['No','Yes'],'AlcoholDrinking':['No','Yes'],'Stroke':['No','Yes'],'DiffWalking':['No','Yes'],'Sex':['Female','Male'],'AgeCategory':['18-24','25-29','30-34','35-39','40-44','45-49','50-54','55-59','60-64','65-69','70-74','75-79','80 or older'],'Race':['White','Black','Asian','American Indian/Alaskan Native','Other','Hispanic'],'Diabetic':['No','Yes','No, borderline diabetes','Yes (during pregnancy)'],'PhysicalActivity':['No','Yes'],'GenHealth':['Excellent','Very good','Good','Fair','Poor'],'Asthma':['No','Yes'],'KidneyDisease':['No','Yes'],'SkinCancer':['No','Yes'],'gender':['Female','Male','Other'],'ever_married':['No','Yes'],'work_type':['Private','Self-employed','Govt_job','children','Never_worked'],'Residence_type':['Urban','Rural'],'smoking_status':['formerly smoked','never smoked','smokes','Unknown']}
ages=['18–24','25–29','30–34','35–39','40–44','45–49','50–54','55–59','60–64','65–69','70–74','75–79','80+']
labels={'HighBP':'High blood pressure history','HighChol':'High cholesterol history','CholCheck':'Cholesterol check in past 5 years','HeartDiseaseorAttack':'Heart disease or heart attack history','PhysActivity':'Physical activity in past 30 days','Fruits':'Fruit at least once daily','Veggies':'Vegetables at least once daily','HvyAlcoholConsump':'Heavy alcohol consumption','AnyHealthcare':'Healthcare coverage','NoDocbcCost':'Unable to see doctor due to cost','DiffWalk':'Difficulty walking','MentHlth':'Poor mental health days (past 30)','PhysHlth':'Poor physical health days (past 30)','Smoker':'Smoked at least 100 cigarettes in lifetime','Stroke':'Stroke history','GenHlth':'General health'}
def field(f, disease_key=None):
    key = disease_key or globals()["key"]
    def select(*args,**kwargs): return st.selectbox(*args,key=key+"_"+f,**kwargs)
    def number(*args,**kwargs): return st.number_input(*args,key=key+"_"+f,**kwargs)
    label=labels.get(f,f.replace('_',' '))
    if key=='diabetes':
        if f=='Age': return select('Age group',range(1,14),format_func=lambda i:ages[i-1])
        if f=='Sex': return select('Sex',[0,1],format_func=lambda i:['Female','Male'][i])
        if f=='GenHlth': return select(label,range(1,6),format_func=lambda i:['Excellent','Very good','Good','Fair','Poor'][i-1])
        if f=='Education': return select('Education level',range(1,7),format_func=lambda i:['Never attended / kindergarten','Grades 1–8','Grades 9–11','High school graduate','Some college / technical school','College graduate'][i-1])
        if f=='Income': return select('Annual household income (USD, survey categories)',range(1,9),format_func=lambda i:['Under $10k','$10k–14,999','$15k–19,999','$20k–24,999','$25k–34,999','$35k–49,999','$50k–74,999','$75k+'][i-1])
        if f in ['MentHlth','PhysHlth']: return number(label,0,30,0)
        if f=='BMI': return number('BMI',12,98,25)
        return select(label,[0,1],format_func=lambda i:['No','Yes'][i])
    if f in categories: return select(label,categories[f])
    if f in ['BMI','bmi']: return number('BMI',10.0,100.0,25.0)
    if f=='age': return number('Age (years)',0.08,82.0,40.0)
    if f=='avg_glucose_level': return number('Average glucose level (mg/dL)',50.0,300.0,100.0)
    if f in ['PhysicalHealth','MentalHealth']: return number(label,0,30,0)
    if f=='SleepTime': return number('Sleep hours',1,24,7)
    if f in ['hypertension','heart_disease']: return select(label,[0,1],format_func=lambda i:['No','Yes'][i])
    raise ValueError(f'Unsupported feature: {f}')

if page=='Overview':
    a,b,c,d=st.columns(4)
    a.metric('Dataset records','578,585'); b.metric('Disease modules','03'); c.metric('ML algorithms','04'); d.metric('Model configurations','12')
    st.subheader('Explore disease modules')
    for col,(title,count,desc) in zip(st.columns(3),[('Diabetes','253,680','Explore metabolic and lifestyle indicators.'),('Heart Disease','319,795','Explore cardiovascular and general health indicators.'),('Stroke','5,110','Explore demographic and clinical indicators.')]):
        with col:
            st.markdown(f'<div class="tile"><div class="tag">RESEARCH MODULE</div><h3>{title}</h3><p>{desc}</p><b>{count} dataset records</b></div>',unsafe_allow_html=True)
    st.subheader('Machine learning research workflow')
    for col,(title,desc) in zip(st.columns(3),[('01 / Explore','Inspect distributions and relationships in the EDA gallery.'),('02 / Compare','Compare Logistic Regression, Random Forest, Gradient Boosting and XGBoost.'),('03 / Interpret','Review prediction outputs and global feature importance.')]):
        with col: st.markdown(f'<div class="tile"><h3>{title}</h3><p>{desc}</p></div>',unsafe_allow_html=True)
    st.info('Choose a disease and workspace from the sidebar to begin. The datasets describe disease status or history, not future disease onset.')
elif page=='Patient Registration':
    st.subheader('Patient registration · fictional details only')
    with st.form('register'):
        pn=st.text_input('Patient full name',max_chars=100)
        ref=st.text_input('Referred by (optional)',max_chars=100)
        if st.form_submit_button('Register patient'):
            if pn.strip():
                st.session_state.patient={'Patient name':pn.strip(),'Patient ID':'KKL-P-'+uuid4().hex[:12].upper(),'Referred by':ref.strip() or 'Not specified'}
            else: st.warning('Enter a fictional name.')
    if st.session_state.patient: st.json(st.session_state.patient)
    if st.button('New patient / clear session records'):
        st.session_state.patient={}; st.session_state.history=[]; st.rerun()
elif page in ['Prediction','Multi-Disease Assessment']:
    modules=[(name,key)] if page=='Prediction' else [('Diabetes','diabetes'),('Heart Disease','heart'),('Stroke','stroke')]
    try:
        with st.form('assessment_'+page+key):
            pn=st.text_input('Patient full name *',value=st.session_state.patient.get('Patient name',''),max_chars=100)
            ref=st.text_input('Referred by (optional)',value=st.session_state.patient.get('Referred by',''),max_chars=100)
            inputs=[]
            for title,k in modules:
                model,meta=load(k)
                st.subheader(title); st.caption('Selected model: '+str(meta['model_name']))
                values={}
                with st.container():
                    cols=st.columns(3)
                    for i,f in enumerate(meta['input_features']):
                        with cols[i%3]: values[f]=field(f,k)
                inputs.append((title,k,model,meta,values))
            submitted=st.form_submit_button('Run research assessment')
        if submitted:
            if not pn.strip(): st.warning('Enter a fictional patient name.')
            else:
                old=st.session_state.patient
                patient={'Patient name':pn.strip(),'Patient ID':old.get('Patient ID') if old.get('Patient name')==pn.strip() else 'KKL-P-'+uuid4().hex[:12].upper(),'Referred by':ref.strip() or 'Not specified'}
                st.session_state.patient=patient.copy()
                patient.update({'Report ID':'KKL-R-'+uuid4().hex[:12].upper(),'Assessment date & time':datetime.now(timezone.utc).strftime('%d %b %Y, %H:%M UTC')})
                items=[]
                for title,k,model,meta,values in inputs:
                    x=engineer(pd.DataFrame([values]),k)[meta['model_features']]
                    score=float(model.predict_proba(x)[0,1]); pred=int(model.predict(x)[0])
                    age=ages[int(values['Age'])-1] if k=='diabetes' else values['AgeCategory'] if k=='heart' else values['age']
                    sex=['Female','Male'][int(values['Sex'])] if k=='diabetes' else values['Sex'] if k=='heart' else values['gender']
                    items.append(dict(name=title,model=meta['model_name'],score=score,pred=pred,values=values,age=age,sex=sex))
                patient['Age / age group']='; '.join(f'{i["name"]}: {i["age"]}' for i in items)
                patient['Gender / sex']='; '.join(f'{i["name"]}: {i["sex"]}' for i in items)
                first=items[0]
                report=prediction_pdf(first['name'],first['model'],first['score'],first['pred'],first['values'],patient,items[1:])
                st.session_state.history.append(dict(patient=patient,items=items,pdf=report,workspace=page))
        matches=[r for r in st.session_state.history if r['workspace']==page and (page!='Prediction' or r['items'][0]['name']==name)]
        if matches:
            r=matches[-1]; st.subheader('Latest assessment · '+r['patient']['Patient name'])
            for item in r['items']:
                st.metric(item['name']+' · uncalibrated score',f'{item["score"]:.1%}')
                st.progress(min(1.,max(0.,item['score'])))
                st.write(f'Class {item["pred"]} · '+('Positive dataset class' if item['pred']==1 else 'Negative dataset class')+' · '+str(item['model']))
            st.caption('Not a clinical probability or diagnosis. Neither class rules disease in or out.')
            st.download_button('Download PDF report',r['pdf'],file_name=r['patient']['Report ID']+'.pdf',mime='application/pdf',on_click='ignore')
    except Exception as e: st.error(f'Cannot run prediction: {e}')
elif page=='Prediction History':
    st.caption('Session only. No permanent patient database.')
    if st.button('Clear history'): st.session_state.history=[]; st.rerun()
    for r in reversed(st.session_state.history):
        with st.expander(r['patient']['Report ID']+' · '+r['patient']['Patient name']):
            st.dataframe(pd.DataFrame([{k:i[k] for k in ['name','model','score','pred']} for i in r['items']]))
            st.download_button('Download PDF',r['pdf'],file_name=r['patient']['Report ID']+'.pdf',key=r['patient']['Report ID'])
elif page=='Dataset Explorer':
    p=next((p for p in (ROOT/'datasets'/f'{key}.csv.gz', ROOT/'datasets'/f'{key}.csv.csv', ROOT/'datasets'/f'{key}.csv') if p.is_file()), ROOT/'datasets'/f'{key}.csv.csv')
    if not p.exists():
        st.info('Upload the datasets folder to enable raw dataset exploration.')
    else:
        df=pd.read_csv(p); st.metric('Records',len(df)); st.dataframe(df.head(200)); st.dataframe(df.isna().sum().rename('Missing values')); st.dataframe(df.describe(include='all').T)
        col=st.selectbox('Explore feature',df.columns); st.bar_chart(df[col].value_counts().head(30))
elif page=='About Us':
    st.subheader('Intelligent insights. Data-driven healthcare research.')
    st.write('MediPredict AI is an academic machine learning platform for exploring disease classification across diabetes, heart disease and stroke.')
    st.subheader('Meet the developer'); st.markdown('**Safi Ur Rehman**  \nBSD-030 | 5th Semester | BS Data Science')
    st.write('578,585 dataset records · 4 algorithms · 12 model configurations')
    st.caption('Khawaja Ki LAB (KKL) is project report branding, not a clinical laboratory service.')
elif page=='How It Works':
    for title,desc in [('01 Data collection','Three disease datasets'),('02 Preprocessing','Cleaning and feature engineering'),('03 Training','Logistic Regression, Random Forest, Gradient Boosting and XGBoost'),('04 Evaluation','Held-out metrics and cross-validation'),('05 Prediction','Saved model inference'),('06 Reporting','Research PDF with patient reference and QR code')]:
        st.subheader(title); st.write(desc)
elif page=='FAQs':
    for q,a in [('Is this a diagnosis?','No. Academic research only.'),('Are scores clinical probabilities?','No. Scores are uncalibrated model outputs.'),('Are patient details stored?','Only in the current session; use fictional details.'),('Can I download reports?','Yes, individual and combined PDF reports.')]:
        with st.expander(q): st.write(a)
elif page=='Contact Us':
    st.write('Project developer: Safi Ur Rehman · BSD-030')
    st.link_button('GitHub repository','https://github.com/usman34132-ui/MediPredict-AI')
    st.caption('No email address has been supplied.')
elif page=='System Status':
    rows=[]
    for k in ['diabetes','heart','stroke']:
        for p in [ROOT/'models'/f'{k}_model.pkl',ROOT/'models'/f'{k}_metadata.pkl',ROOT/'results'/k/'model_comparison.csv',ROOT/'datasets'/f'{k}.csv.gz']:
            rows.append({'File':str(p.relative_to(ROOT)),'Available':p.exists()})
    st.dataframe(pd.DataFrame(rows)); st.caption('File presence only; not clinical or inference validation.')
elif page=='Model performance':
    st.subheader(name+' — evaluation')
    p=folder/'model_comparison.csv'
    if p.exists():
        df=pd.read_csv(p); st.dataframe(df,hide_index=True)
        st.download_button("Download evaluation CSV",p.read_bytes(),file_name=p.name)
        if "ROC AUC" in df: st.write("Leaderboard (ROC AUC)"); st.dataframe(df.sort_values("ROC AUC",ascending=False),hide_index=True)
        cols=[c for c in ['Accuracy','Precision','Recall','F1 Score','ROC AUC','Average Precision'] if c in df]
        st.bar_chart(df.set_index('Model')[cols])
    else: st.info('Upload the exported model comparison CSV.')
    for p in sorted(folder.glob('*.png')):
        if any(s in p.stem.lower() for s in ['roc_curve','confusion','precision_recall','cross_validation','model_comparison']): st.image(str(p),caption=p.stem)
elif page=='EDA gallery':
    st.subheader(name+' — exploratory analysis')
    images=[p for p in sorted(folder.glob('*.png')) if not any(s in p.stem.lower() for s in ['roc_curve','confusion','precision_recall','cross_validation','model_comparison','feature_importance'])]
    if not images: st.info('Upload exported EDA figures.')
    for i in range(0,len(images),2):
        for col,p in zip(st.columns(2),images[i:i+2]):
            with col: st.image(str(p),caption=p.stem.replace('_',' ').title())
else:
    st.subheader(name+' — permutation importance')
    p=folder/'feature_importance.csv'
    if p.exists():
        df=pd.read_csv(p); st.dataframe(df,hide_index=True); st.bar_chart(df.head(15).set_index('Feature')['Importance'])
        st.caption('Global model importance, not causal effects or individual explanations.')
    else: st.info('Upload the exported feature importance CSV.')

st.markdown('<div class="footer"><b>MediPredict AI</b> · Academic machine learning project<br>Project by Safi Ur Rehman · BSD-030 · 5th Semester<br>Educational research only — not for clinical decisions.</div>',unsafe_allow_html=True)

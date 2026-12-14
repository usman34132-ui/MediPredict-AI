import streamlit as st
import pandas as pd
import joblib
from pathlib import Path

st.set_page_config(page_title='MediPredict AI', page_icon='🩺', layout='wide')
ROOT = Path(__file__).parent
st.markdown('''<style>.stApp {background: #f4f8fb;color:#142b3a} [data-testid="stSidebar"] {background:#e3f0f1} .hero {background:#103f49;color:white;padding:32px;border-radius:18px;margin-bottom:24px} </style>''', unsafe_allow_html=True)
st.markdown('<div class="hero"><h1>MediPredict AI</h1><p>Multi-disease prediction · Ensemble machine learning · Research dashboard</p></div>', unsafe_allow_html=True)
st.warning('Educational research prototype only. Not a diagnosis, clinical risk estimate, or substitute for medical care. Do not enter identifying information.')
name = st.sidebar.selectbox('Disease module', ['Diabetes','Heart Disease','Stroke'])
key = {'Diabetes':'diabetes','Heart Disease':'heart','Stroke':'stroke'}[name]
page = st.sidebar.radio('Navigation',['Overview','Prediction','Model performance','EDA gallery','Explainability'])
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
def field(f):
    label=labels.get(f,f.replace('_',' '))
    if key=='diabetes':
        if f=='Age': return st.selectbox('Age group',range(1,14),format_func=lambda i:ages[i-1])
        if f=='Sex': return st.selectbox('Sex',[0,1],format_func=lambda i:['Female','Male'][i])
        if f=='GenHlth': return st.selectbox(label,range(1,6),format_func=lambda i:['Excellent','Very good','Good','Fair','Poor'][i-1])
        if f=='Education': return st.selectbox('Education level',range(1,7),format_func=lambda i:['Never attended / kindergarten','Grades 1–8','Grades 9–11','High school graduate','Some college / technical school','College graduate'][i-1])
        if f=='Income': return st.selectbox('Annual household income (USD, survey categories)',range(1,9),format_func=lambda i:['Under $10k','$10k–14,999','$15k–19,999','$20k–24,999','$25k–34,999','$35k–49,999','$50k–74,999','$75k+'][i-1])
        if f in ['MentHlth','PhysHlth']: return st.number_input(label,0,30,0)
        if f=='BMI': return st.number_input('BMI',12,98,25)
        return st.selectbox(label,[0,1],format_func=lambda i:['No','Yes'][i])
    if f in categories: return st.selectbox(label,categories[f])
    if f in ['BMI','bmi']: return st.number_input('BMI',10.0,100.0,25.0)
    if f=='age': return st.number_input('Age (years)',0.08,82.0,40.0)
    if f=='avg_glucose_level': return st.number_input('Average glucose level (mg/dL)',50.0,300.0,100.0)
    if f in ['PhysicalHealth','MentalHealth']: return st.number_input(label,0,30,0)
    if f=='SleepTime': return st.number_input('Sleep hours',1,24,7)
    if f in ['hypertension','heart_disease']: return st.selectbox(label,[0,1],format_func=lambda i:['No','Yes'][i])
    raise ValueError(f'Unsupported feature: {f}')

if page=='Overview':
    st.subheader('Research overview')
    a,b,c=st.columns(3)
    a.metric('Dataset records','578,585'); b.metric('Disease modules','3'); c.metric('Model configurations','12')
    st.write('Compare Logistic Regression, Random Forest, Gradient Boosting and XGBoost using the exported research results.')
    st.info('These datasets describe disease status or history; the models do not establish future disease onset.')
elif page=='Prediction':
    st.subheader(name+' — research prediction')
    try:
        model,meta=load(key)
        st.caption('Selected model: '+meta['model_name'])
        with st.form('prediction'):
            cols=st.columns(3); values={}
            for i,f in enumerate(meta['input_features']):
                with cols[i%3]: values[f]=field(f)
            submitted=st.form_submit_button('Run research prediction')
        if submitted:
            x=engineer(pd.DataFrame([values]),key)[meta['model_features']]
            score=float(model.predict_proba(x)[0,1]); pred=int(model.predict(x)[0])
            st.metric('Uncalibrated model score',f'{score:.3f}')
            st.progress(min(1.,max(0.,score)))
            st.write('Model output class:',pred)
            st.caption('Class 1 = positive dataset label; class 0 = negative dataset label. Neither rules in nor rules out disease.')
    except Exception as e: st.error(f'Cannot run prediction: {e}')
elif page=='Model performance':
    st.subheader(name+' — evaluation')
    p=folder/'model_comparison.csv'
    if p.exists():
        df=pd.read_csv(p); st.dataframe(df,hide_index=True)
        cols=[c for c in ['Accuracy','Precision','Recall','F1 Score','ROC AUC','Average Precision'] if c in df]
        st.bar_chart(df.set_index('Model')[cols])
    else: st.info('Upload the exported model comparison CSV.')
    for p in sorted(folder.glob('*.png')):
        if any(s in p.stem.lower() for s in ['roc_curve','confusion','precision_recall','cross_validation','model_comparison']): st.image(str(p),caption=p.stem)
elif page=='EDA gallery':
    st.subheader(name+' — exploratory analysis')
    images=[p for p in sorted(folder.glob('*.png')) if not any(s in p.stem.lower() for s in ['roc_curve','confusion','precision_recall','cross_validation','model_comparison','feature_importance'])]
    if not images: st.info('Upload exported EDA figures.')
    for i,p in enumerate(images):
        st.image(str(p),caption=p.stem)
else:
    st.subheader(name+' — permutation importance')
    p=folder/'feature_importance.csv'
    if p.exists():
        df=pd.read_csv(p); st.dataframe(df,hide_index=True); st.bar_chart(df.head(15).set_index('Feature')['Importance'])
        st.caption('Global model importance, not causal effects or individual explanations.')
    else: st.info('Upload the exported feature importance CSV.')

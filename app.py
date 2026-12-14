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
elif page=='Prediction':
    st.subheader(name+' — research prediction')
    try:
        model,meta=load(key)
        st.caption('Selected model: '+meta['model_name'])
        with st.form('prediction_'+key):
            st.markdown('### Patient information')
            st.caption('Use fictional details for academic demonstration. Details are not saved to a database.')
            a,b=st.columns(2)
            patient_name=a.text_input('Patient full name *',max_chars=100)
            referred_by=b.text_input('Referred by (optional)',max_chars=100)
            st.markdown('### Assessment inputs')
            cols=st.columns(3); values={}
            for i,f in enumerate(meta['input_features']):
                with cols[i%3]: values[f]=field(f)
            submitted=st.form_submit_button('Run research prediction')
        if submitted and not patient_name.strip():
            st.warning('Enter a fictional patient name before running the prediction.')
        if submitted and patient_name.strip():
            if key=='diabetes':
                age_display=ages[int(values['Age'])-1]
                gender_display=['Female','Male'][int(values['Sex'])]
            elif key=='heart':
                age_display=values['AgeCategory']; gender_display=values['Sex']
            else:
                age_display=values['age']; gender_display=values['gender']
            now=datetime.now(timezone.utc)
            patient={'Patient name':patient_name.strip(),'Patient ID':'KKL-P-'+uuid4().hex[:12].upper(),'Report ID':'KKL-R-'+uuid4().hex[:12].upper(),'Age / age group':age_display,'Gender / sex':gender_display,'Referred by':referred_by.strip() or 'Not specified','Assessment date & time':now.strftime('%d %b %Y, %H:%M UTC')}
            x=engineer(pd.DataFrame([values]),key)[meta['model_features']]
            score=float(model.predict_proba(x)[0,1]); pred=int(model.predict(x)[0])
            pct=min(100.,max(0.,score*100))
            accent='#b91c1c' if pred==1 else '#087e83'
            status='Positive class detected' if pred==1 else 'Negative class detected'
            headline=f'{name} — Positive Classification' if pred==1 else f'{name} — Negative Classification'
            st.markdown(f'''<div style="background:white;border:1px solid #dce6ef;border-radius:24px;overflow:hidden;margin:24px 0;box-shadow:0 12px 30px #10243c12">
<div style="background:linear-gradient(115deg,#10243c,#16486a);padding:26px;color:white"><div class="eyebrow">MEDIPREDICT AI / RESEARCH ASSESSMENT</div><h2 style="color:white;margin:8px 0">{name} Prediction Report</h2><div style="color:#d3e8f5">Analysis completed successfully</div></div>
<div style="display:flex;flex-wrap:wrap;align-items:center;gap:32px;padding:30px"><div style="width:170px;height:170px;border-radius:50%;background:conic-gradient({accent} {pct}%,#e5e7eb 0);display:grid;place-items:center;flex-shrink:0"><div style="background:white;border-radius:50%;width:148px;height:148px;display:flex;flex-direction:column;align-items:center;justify-content:center"><strong style="font-size:34px;color:#14243b">{pct:.1f}%</strong><span style="font-size:11px;color:#52667b">MODEL SCORE</span></div></div><div style="flex:1;min-width:200px"><div style="color:{accent};font-weight:700;letter-spacing:1px;font-size:12px">{status.upper()}</div><h2 style="color:#14243b;margin:10px 0">{headline}</h2><p style="color:#52667b">Model output: Class {pred}<br>Selected model: {escape(str(meta['model_name']))}</p></div></div>
<div style="padding:20px 30px;border-top:1px solid #dce6ef;color:#52667b;font-size:14px">Uncalibrated model score, not a clinical probability. The predicted class reflects the dataset label, not a diagnosis or future disease risk. Neither class rules disease in or out.</div></div>''',unsafe_allow_html=True)
            st.subheader('Patient assessment details')
            st.table(pd.DataFrame(list(patient.items()),columns=['Field','Details']))
            report=prediction_pdf(name,meta['model_name'],score,pred,values,patient)
            st.download_button('Download PDF prediction report',report,file_name=f'{patient["Report ID"]}_{key}.pdf',mime='application/pdf',on_click='ignore')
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

# Mediwatch


Impact of HbA1c Measurement on Hospital Readmission Rates:
=============================================================
To investigate whether measuring HbA1c (a marker of long-term blood glucose control) during hospital admission is associated with lower readmission rates in diabetic patients.

	Key Inclusion Criteria
	===============================
	Inpatient encounters only.
	Diabetes was diagnosed during the encounter.
	Stay between 1–14 days.
	Lab tests and medications administered.

	Key Variables
	==============
	HbA1c test status: Measured or not; if measured, result categorized as normal or high.
	Medication change: Whether diabetic medication was adjusted.
	Readmission: Within 30 days or not.


	Methods
	=========
	Multivariable logistic regression to assess the impact of HbA1c testing on readmission.
	Controlled for: age, race, admission type, primary diagnosis, medical specialty, and time in hospital.
	Analyzed interactions between variables.


	Main Findings
	===============
	Only 18.4% of diabetic patients had their HbA1c measured during hospital stay.
	Medication changes occurred more often when HbA1c was measured (55% vs 42.5%).
	Readmission rates were lower when HbA1c was measured (8.7% vs 9.4%).
	Greatest benefit was observed when diabetes was the primary diagnosis.
	HbA1c measurement was a better predictor of reduced readmission than the actual test result.



Business Problem we have to solve from reasearch data 
=========================================================
Navigating the intricate landscape of healthcare, the challenge of patient readmission emerges as a critical concern that demands innovative solutions. 
Patient readmission, or the return of a patient to the hospital shortly after discharge, not only poses a significant financial burden on healthcare systems but also underscores potential gaps in patient care. 
High rates of readmission often signal unresolved health issues, insufficient post-discharge support, or inadequate coordination among healthcare providers. 
This recurrent cycle not only impacts the well-being of patients but also places additional strain on healthcare resources. 
Addressing the problem of patient readmission is not merely about reducing costs; 
it is fundamentally rooted in a commitment to enhancing the overall quality of patient care, ensuring seamless transitions between hospital and home, 
and ultimately fostering a healthcare system that prioritizes sustained well-being and optimal recovery.


Technical Problem
==================
With MediWatch, our aim is to design a predictive model to assess and anticipate the likelihood of patient readmission.

MediWatch should analyze a myriad of patient-specific factors, 
such as medical history, 
demographic information, 
treatment protocols, 
post-discharge 
follow-ups etc. 
---to generate a comprehensive prediction model.

The system aims to proactively identify individuals at a higher risk of readmission, 
allowing healthcare providers to implement targeted interventions and personalized care plan


Objective 
==========
MLOps ensures the seamless integration of machine learning models into the healthcare workflow. 
By establishing robust deployment pipelines and monitoring mechanisms, MLOps facilitates the efficient transition of predictive models from development to production, 
enabling healthcare professionals to leverage these models in real-world scenarios.
Additionally, MLOps contributes to model performance monitoring and management. 
In the dynamic healthcare environment, 
patient conditions and treatment protocols evolve. 
MLOps enables continuous monitoring of model performance, 
allowing for timely updates and refinements to ensure the predictive accuracy of the model aligns with the evolving healthcare landscape.

Evaluate your proficiency in the complete Machine Learning (ML) lifecycle
==================================================================================
extending beyond conventional model development. In addition to assessing your modeling skills, 
This problem aims to gauge your understanding and application of MLOps practices throughout the ML workflow. 
This holistic evaluation seeks to measure your competency in handling the end-to-end ML process, 
Incorporating MLOps principles to guarantee the model's reliability, scalability, security, and compliance with ethical standards.





---  ------                    --------------   ----- 
 0   encounter_id              101766 non-null  int64   Unique identifier of an encounter
 1   patient_nbr               101766 non-null  int64   Unique identifier of a patient
 2   race                      101766 non-null  object  Values: Caucasian, Asian, African American, Hispanic, and other 
 3   gender                    101766 non-null  object  Values: male, female, and unknown/invalid
 4   age                       101766 non-null  object  Grouped in 10-year intervals: [0, 10), [10, 20), ..., [90, 100)
 5   weight                    101766 non-null  object  Weight in pounds   														90%
 6   admission_type_id         101766 non-null  int64   Integer identifier corresponding to 9 distinct values, for example, emergency, urgent, elective, newborn, and not available
 7   discharge_disposition_id  101766 non-null  int64   Integer identifier corresponding to 29 distinct values, for example, discharged to home, expired, and not available
 8   admission_source_id       101766 non-null  int64   Integer identifier corresponding to 21 distinct values, for example, physician referral,emergency room, and transfer from a hospital
 9   time_in_hospital          101766 non-null  int64   Integer number of days between admission and discharge
 10  payer_code                101766 non-null  object  Integer identifier corresponding to 23 distinct values, for example, Blue Cross\Blue Shield, Medicare, and self-pay Integer identifier of a specialty of the admitting physician, corresponding to 84 distinct 	 52%
 11  medical_specialty         101766 non-null  object  values, for example, cardiology, internal medicine, family\general practice, and  surgeon                                                                                                                        53 % 
 12  num_lab_procedures        101766 non-null  int64   Number of lab tests performed during the encounter
 13  num_procedures            101766 non-null  int64   Number of procedures (other than lab tests) performed during the encounter
 14  num_medications           101766 non-null  int64   Number of distinct generic names administered during the encounter
 15  number_outpatient         101766 non-null  int64   Number of outpatient visits of the patient in the year preceding the encounter
 16  number_emergency          101766 non-null  int64   Number of emergency visits of the patient in the year preceding the encounter 
 17  number_inpatient          101766 non-null  int64   Number of inpatient visits of the patient in the year preceding the encounter
 18  diag_1                    101766 non-null  object  The primary diagnosis (coded as first three digits of ICD9); 848 distinct values
 19  diag_2                    101766 non-null  object  Secondary diagnosis (coded as first three digits of ICD9); 923 distinct values
 20  diag_3                    101766 non-null  object  Additional secondary diagnosis (coded as first three digits of ICD9); 954 distinct values 1
 21  number_diagnoses          101766 non-null  int64   Number of diagnoses entered to the system
 22  max_glu_serum             5346 non-null    object  Indicates the range of the result or if the test was not taken. Values: “>200,” “>300,” “normal,” and “none” if not measured Indicates the range of the result or if the test was not taken. Values: “>8” if the result
 23  A1Cresult                 17018 non-null   object  was greater than 8%, “>7” if the result was greater than 7% but less than 8%, “normal” if the result was less than 7%, and “none” if not measured.
 24  metformin                 101766 non-null  object
 25  repaglinide               101766 non-null  object
 26  nateglinide               101766 non-null  object
 27  chlorpropamide            101766 non-null  object
 28  glimepiride               101766 non-null  object
 29  acetohexamide             101766 non-null  object
 30  glipizide                 101766 non-null  object
 31  glyburide                 101766 non-null  object
 32  tolbutamide               101766 non-null  object
 33  pioglitazone              101766 non-null  object
 34  rosiglitazone             101766 non-null  object
 35  acarbose                  101766 non-null  object
 36  miglitol                  101766 non-null  object
 37  troglitazone              101766 non-null  object
 38  tolazamide                101766 non-null  object	
 39  examide                   101766 non-null  object
 40  citoglipton               101766 non-null  object
 41  insulin                   101766 non-null  object
 42  glyburide-metformin       101766 non-null  object
 43  glipizide-metformin       101766 non-null  object
 44  glimepiride-pioglitazone  101766 non-null  object
 45  metformin-rosiglitazone   101766 non-null  object
 46  metformin-pioglitazone    101766 non-null  object
 47  change                    101766 non-null  object  Indicates if there was a change in diabetic medications (either dosage or generic name). Values: “change” and “no change”
 48  diabetesMed               101766 non-null  object  Indicates if there was any diabetic medication prescribed. Values: “yes” and “no”
 49  readmitted                101766 non-null  object  30 days, “>30” if the patient was readmitted in more than 30 days, and “No” for no record of readmission. 
 
 
 Data shape 
 ==========
 (101766, 50)
 
 
 null or NA columns 80%
 ===================
 max_glu_serum	96420
 A1Cresult	    84748 
 
 
 Columns considered for EDA  ( reset or dropped)
 ===================================================
 0   encounter_id              101766 non-null  int64   Unique identifier of an encounter
 1   patient_nbr               101766 non-null  int64   Unique identifier of a patient
 
 2   race                      101766 non-null  object  Values: Caucasian, Asian, African American, Hispanic, and other 
 3   gender                    101766 non-null  object  Values: male, female, and unknown/invalid
 4   age                       101766 non-null  object  Grouped in 10-year intervals: [0, 10), [10, 20), ..., [90, 100)
  
 9   time_in_hospital          101766 non-null  int64   Integer number of days between admission and discharge
 15  number_outpatient         101766 non-null  int64   Number of outpatient visits of the patient in the year preceding the encounter
 16  number_emergency          101766 non-null  int64   Number of emergency visits of the patient in the year preceding the encounter 
 17  number_inpatient          101766 non-null  int64   Number of inpatient visits of the patient in the year preceding the encounter
 47  change                    101766 non-null  object  Indicates if there was a change in diabetic medications (either dosage or generic name). Values: “change” and “no change”
 48  diabetesMed               101766 non-null  object  Indicates if there was any diabetic medication prescribed. Values: “yes” and “no”
 49  readmitted                101766 non-null  object  30 days, “>30” if the patient was readmitted in more than 30 days, and “No” for no record of readmission. 
 18  diag_1                    101766 non-null  object  The primary diagnosis (coded as first three digits of ICD9); 848 distinct values
 19  diag_2                    101766 non-null  object  Secondary diagnosis (coded as first three digits of ICD9); 923 distinct values
 20  diag_3                    101766 non-null  object  Additional secondary diagnosis (coded as first three digits of ICD9); 954 distinct values 1
 
 
 
Circulatory 390–459, 785 21,411 30.6% Diseases of the circulatory system

Respiratory 460–519, 786 9,490 13.6% Diseases of the respiratory system

Digestive 520–579, 787 6,485 9.3% Diseases of the digestive system

Diabetes 250.xx 5,747 8.2% Diabetes mellitus

Injury 800–999 4,697 6.7% Injury and poisoning

Musculoskeletal 710–739 4,076 5.8% Diseases of the musculoskeletal system and connective tissue

Genitourinary 580–629, 788 3,435 4.9% Diseases of the genitourinary system

Neoplasms 140–239 2,536 3.6% Neoplasms
           

Other
	
	240–279, without 250 1,851 2.6% Endocrine, nutritional, and metabolic diseases and immunity	disorders, without diabetes
	680–709, 782 1,846 2.6% Diseases of the skin and subcutaneous tissue
	001–139 1,683 2.4% Infectious and parasitic diseases
	290–319 1,544 2.2% Mental disorders
	E–V 918 1.3% External causes of injury and supplemental classification
	280–289 652 0.9% Diseases of the blood and blood-forming organs
	320–359 634 0.9% Diseases of the nervous system
	630–679 586 0.8% Complications of pregnancy, childbirth, and the puerperium
	360–389 216 0.3% Diseases of the sense org
	
	

 diag_1                  
 diag_2                  
 diag_3                  
 A1Cresult               
 readmitted              
 diag_binary             
 diag_group              
 race_?                  
 gender_Unknown/Invalid  

import os
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors

os.makedirs("reports", exist_ok=True)

def generate_medical_report(prediction_entry, patient_profile=None):
    report_filename = f"reports/prediction_{prediction_entry.id}.pdf"
    
    doc = SimpleDocTemplate(report_filename, pagesize=letter)
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = styles['Heading1']
    title_style.alignment = 1 # Center
    
    sub_title_style = styles['Heading2']
    
    normal_style = styles['Normal']
    
    elements = []
    
    # Title
    elements.append(Paragraph("Diabetes Risk Assessment Report", title_style))
    elements.append(Spacer(1, 20))
    
    # Patient Details
    patient_name = patient_profile.full_name if patient_profile and patient_profile.full_name else "Unknown Patient"
    patient_age = patient_profile.age if patient_profile and patient_profile.age else prediction_entry.Age
    
    elements.append(Paragraph("Patient Information", sub_title_style))
    elements.append(Paragraph(f"<b>Name:</b> {patient_name}", normal_style))
    elements.append(Paragraph(f"<b>Age:</b> {patient_age}", normal_style))
    elements.append(Paragraph(f"<b>Date of Assessment:</b> {prediction_entry.timestamp.strftime('%Y-%m-%d %H:%M:%S')}", normal_style))
    elements.append(Spacer(1, 20))
    
    # Risk Assessment
    elements.append(Paragraph("Risk Assessment Results", sub_title_style))
    # Note: reportlab uses HexColor or named colors. Just hardcode hex if needed.
    risk_color = '#FF0000' if prediction_entry.prediction_result == 1 else '#008000'
    risk_text = f"<font color='{risk_color}'><b>{prediction_entry.risk_level}</b></font> (Probability: {prediction_entry.probability})"
    elements.append(Paragraph(f"<b>Overall Risk Level:</b> {risk_text}", normal_style))
    elements.append(Spacer(1, 20))
    
    # Input Metrics
    elements.append(Paragraph("Health Metrics Analyzed", sub_title_style))
    data = [
        ["Metric", "Value"],
        ["Glucose", str(prediction_entry.Glucose)],
        ["Blood Pressure", str(prediction_entry.BloodPressure)],
        ["BMI", str(prediction_entry.BMI)],
        ["HbA1c", str(prediction_entry.HbA1c)],
        ["Cholesterol", str(prediction_entry.Cholesterol)]
    ]
    
    t = Table(data, colWidths=[200, 100])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('TEXTCOLOR', (0,0), (-1,0), colors.black),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 12),
        ('BACKGROUND', (0,1), (-1,-1), colors.whitesmoke),
        ('GRID', (0,0), (-1,-1), 1, colors.black)
    ]))
    elements.append(t)
    elements.append(Spacer(1, 20))
    
    # Recommendations
    elements.append(Paragraph("AI Recommendations", sub_title_style))
    recommendations = []
    if prediction_entry.Glucose > 140 or prediction_entry.HbA1c > 6.5:
        recommendations.append("Reduce sugar intake and monitor glucose levels frequently.")
    if prediction_entry.BMI > 25:
        recommendations.append("Incorporate at least 30 minutes of physical activity daily.")
    if prediction_entry.BloodPressure > 120:
        recommendations.append("Reduce sodium intake and manage stress to lower blood pressure.")
        
    if not recommendations:
        recommendations.append("Maintain your current healthy lifestyle habits.")
        
    for rec in recommendations:
        elements.append(Paragraph(f"- {rec}", normal_style))
        
    elements.append(Spacer(1, 30))
    elements.append(Paragraph("<i>Note: This is an AI-generated report and should not replace professional medical advice.</i>", normal_style))
    
    doc.build(elements)
    
    return report_filename

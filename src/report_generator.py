from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4


def generate_report(kpis, charts_path="../outputs/charts", output_file="../outputs/report/final_report.pdf"):
    """
    Generate professional PDF report
    """

    doc = SimpleDocTemplate(output_file, pagesize=A4)
    styles = getSampleStyleSheet()
    content = []

    # Title
    content.append(Paragraph("Sales Data Analysis Report", styles["Title"]))
    content.append(Spacer(1, 12))

    # KPIs Section
    content.append(Paragraph("Key Performance Indicators", styles["Heading2"]))
    content.append(Spacer(1, 12))

    for key, value in kpis.items():
        content.append(Paragraph(f"{key}: {value}", styles["Normal"]))

    content.append(Spacer(1, 20))

    # Charts Section
    content.append(Paragraph("Visual Insights", styles["Heading2"]))
    content.append(Spacer(1, 12))

    charts = [
        "sales_by_category.png",
        "profit_by_category.png",
        "top_10_products.png",
        "monthly_sales.png"
    ]

    for chart in charts:
        try:
            img_path = f"{charts_path}/{chart}"
            content.append(Image(img_path, width=400, height=250))
            content.append(Spacer(1, 12))
        except:
            pass

    doc.build(content)

    print("Report generated successfully!")
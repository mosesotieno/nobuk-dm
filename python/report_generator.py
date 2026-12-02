from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle,
)
from reportlab.lib.units import inch
from reportlab.platypus import (
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    SimpleDocTemplate,
    PageBreak,
)


def format_money(value):
    return f"{float(value):,.2f}"


def build_member_report(
        member_name,
        contributions_df,
        output_file):

    doc = SimpleDocTemplate(
        output_file,
        pagesize=A4,
        leftMargin=0.5 * inch,
        rightMargin=0.5 * inch,
        topMargin=0.5 * inch,
        bottomMargin=0.5 * inch,
    )

    styles = getSampleStyleSheet()

    elements = []

    #
    # TITLE
    #

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Heading1"],
        fontSize=18,
        spaceAfter=5,
        alignment=1,
        textColor=colors.HexColor("#1a472a"),
    )

    elements.append(
        Paragraph(
            "LifeCM Building Initiative",
            title_style,
        )
    )

    subtitle_style = ParagraphStyle(
        "CustomSubtitle",
        parent=styles["Heading2"],
        fontSize=14,
        spaceAfter=20,
        alignment=0,
        textColor=colors.HexColor("#666666"),
    )

    elements.append(
        Paragraph(
            f"Contribution Statement — {member_name}",
            subtitle_style,
        )
    )

    #
    # TOTALS
    #

    member_total = contributions_df["amount"].sum()
    member_count = len(contributions_df)

    #
    # THANK YOU LETTER
    #

    thankyou_style = ParagraphStyle(
        "ThankYou",
        parent=styles["Normal"],
        fontSize=11,
        leading=16,
        textColor=colors.HexColor("#1a1a1a"),
    )

    message_html = f"""
    Dear <b>{member_name}</b>,<br/><br/>

    Thank you for your generous contributions
    towards the LifeCM Building Initiative,
    totaling <b>Ksh {format_money(member_total)}</b>
    across
    <b>{member_count}</b>
    contribution{'s' if member_count != 1 else ''}.

    Your support continues to make this vision
    possible and we remain deeply grateful for
    your commitment and sacrifice.

    <br/><br/>

    With heartfelt appreciation,<br/>
    <b>LifeCM Development Committee</b>
    """

    thankyou_box = Table(
        [[Paragraph(message_html, thankyou_style)]],
        colWidths=[7.0 * inch]
    )

    thankyou_box.setStyle(
        TableStyle([
            ('BACKGROUND', (0,0), (-1,-1),
             colors.HexColor('#faf7ee')),

            ('BOX', (0,0), (-1,-1),
             1.5,
             colors.HexColor('#d4af37')),

            ('LEFTPADDING', (0,0), (-1,-1), 18),
            ('RIGHTPADDING', (0,0), (-1,-1), 18),
            ('TOPPADDING', (0,0), (-1,-1), 18),
            ('BOTTOMPADDING', (0,0), (-1,-1), 18),
        ])
    )

    elements.append(thankyou_box)

    elements.append(Spacer(1,20))

    elements.append(
        Paragraph(
            f"Generated on "
            f"{datetime.now().strftime('%Y-%m-%d %H:%M')}",
            styles['Normal']
        )
    )

    elements.append(Spacer(1,20))

    #
    # EVENT SUMMARY
    #

    summary_df = (
        contributions_df
        .groupby(
            ["event_name", "event_date"],
            as_index=False
        )
        .agg(
            contribution_count=("amount", "count"),
            total_amount=("amount", "sum"),
        )
        .sort_values("event_date")
    )

    summary_data = [[
        "Event",
        "Date",
        "Contributions",
        "Total Amount (Ksh)"
    ]]

    for _, row in summary_df.iterrows():

        summary_data.append([
            row.event_name,
            str(row.event_date),
            str(row.contribution_count),
            format_money(row.total_amount)
        ])

    summary_data.append([
        "GRAND TOTAL",
        "",
        str(member_count),
        format_money(member_total)
    ])

    summary_table = Table(
        summary_data,
        colWidths=[
            2.8 * inch,
            1.2 * inch,
            1.2 * inch,
            2.0 * inch,
        ]
    )

    summary_table.setStyle(TableStyle([

        ('BACKGROUND',(0,0),(-1,0),
         colors.HexColor('#1a472a')),

        ('TEXTCOLOR',(0,0),(-1,0),
         colors.whitesmoke),

        ('FONTNAME',(0,0),(-1,0),
         'Helvetica-Bold'),

        ('ALIGN',(0,0),(-1,0),
         'CENTER'),

        ('GRID',(0,0),(-1,-1),
         0.5,
         colors.black),

        ('BACKGROUND',
         (0,-1),
         (-1,-1),
         colors.HexColor('#d4af37')),

        ('FONTNAME',
         (0,-1),
         (-1,-1),
         'Helvetica-Bold'),

        ('ALIGN',
         (3,1),
         (3,-1),
         'RIGHT'),

    ]))

    elements.append(summary_table)

    elements.append(PageBreak())

    #
    # DETAILED CONTRIBUTIONS
    #

    details_data = [[
        "Date",
        "Event",
        "Amount (Ksh)",
        "Group"
    ]]

    details_df = contributions_df.sort_values(
        "contribution_date"
    )

    for _, row in details_df.iterrows():

        notes = row.notes

        if notes is None:
            notes = ""

        notes = str(notes)

        if len(notes) > 50:
            notes = notes[:47] + "..."

        details_data.append([
            str(row.contribution_date),
            row.event_name,
            format_money(row.amount),
            row.group,
        ])

    details_table = Table(
        details_data,
        colWidths=[
            1.2 * inch,
            2.2 * inch,
            1.2 * inch,
            2.4 * inch,
        ]
    )

    details_table.setStyle(TableStyle([

       ('BACKGROUND',(0,0),(-1,0),
        colors.HexColor('#1a472a')),

       ('TEXTCOLOR',(0,0),(-1,0),
        colors.white),

       ('FONTNAME',(0,0),(-1,0),
        'Helvetica-Bold'),

       ('GRID',(0,0),(-1,-1),
        0.5,
        colors.HexColor('#cccccc')),

       ('ROWBACKGROUNDS',
        (0,1),
        (-1,-1),
        [
            colors.white,
            colors.HexColor('#f5f5f5')
        ]),

       ('ALIGN',
        (2,1),
        (2,-1),
        'RIGHT')

    ]))

    heading = ParagraphStyle(
        "Heading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#1a472a")
    )

    elements.append(
        Paragraph(
            "Detailed Contribution History",
            heading
        )
    )

    elements.append(Spacer(1,10))
    elements.append(details_table)

    #
    # BUILD
    #

    doc.build(elements)
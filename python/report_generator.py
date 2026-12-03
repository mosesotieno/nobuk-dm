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
    Image,
)

import io
import pandas as pd

try:
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib import ticker as mticker
    import matplotlib.dates as mdates
    _HAS_MPL = True
except ImportError:
    _HAS_MPL = False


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
        alignment=1,
        textColor=colors.HexColor("#666666"),
    )

    elements.append(
        Paragraph(
            f"Contribution Statement of {member_name}",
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

    Your support continues to make the building project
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

    #elements.append(summary_table)

    elements.append(summary_table)

    # ==================================================================
    # TIME-SERIES CHART
    # ==================================================================
    if _HAS_MPL:
        try:
            # ---------------- Prepare data ----------------
            ts_df = contributions_df.copy()
            ts_df["contribution_date"] = pd.to_datetime(
                ts_df["contribution_date"], errors="coerce"
            )
            ts_df["amount"] = pd.to_numeric(
                ts_df["amount"], errors="coerce"
            ).fillna(0)
            ts_df = ts_df.dropna(subset=["contribution_date"])

            if not ts_df.empty:
                daily = (
                    ts_df.groupby("contribution_date", as_index=False)["amount"]
                    .sum()
                    .sort_values("contribution_date")
                )
                daily["cumulative"] = daily["amount"].cumsum()

                # Bar width in days so bars never overlap
                if len(daily) > 1:
                    gaps = daily["contribution_date"].diff().dt.days.dropna()
                    bar_width = float(max(0.75 * gaps.median(), 0.6)) if len(gaps) else 1.0
                else:
                    bar_width = 1.0

                # ---------------- Build figure ----------------
                fig = Figure(figsize=(10, 4.3), dpi=200)
                FigureCanvasAgg(fig)
                ax1 = fig.add_subplot(111)

                fig.patch.set_facecolor("white")
                ax1.set_facecolor("#faf7ee")

                # Daily contribution bars
                ax1.bar(
                    daily["contribution_date"],
                    daily["amount"],
                    width=bar_width,
                    color="#1a472a",
                    edgecolor="#0f2d1a",
                    linewidth=0.6,
                    alpha=0.9,
                    label="Daily contribution",
                    zorder=2,
                )

                ax1.set_xlabel("Date", fontsize=10, color="#333", labelpad=8)
                ax1.set_ylabel(
                    "Daily contribution (Ksh)",
                    fontsize=10, color="#1a472a", labelpad=8,
                )
                ax1.tick_params(axis="y", colors="#1a472a", labelsize=9)
                ax1.tick_params(axis="x", colors="#333", labelsize=8)
                ax1.yaxis.set_major_formatter(
                    mticker.FuncFormatter(lambda v, _: f"{v:,.0f}")
                )

                # Cumulative line on secondary axis
                ax2 = ax1.twinx()
                ax2.plot(
                    daily["contribution_date"],
                    daily["cumulative"],
                    color="#d4af37",
                    linewidth=2.4,
                    marker="o",
                    markersize=5,
                    markerfacecolor="white",
                    markeredgecolor="#8c6d10",
                    markeredgewidth=1.3,
                    label="Cumulative total",
                    zorder=3,
                )
                ax2.set_ylabel(
                    "Cumulative total (Ksh)",
                    fontsize=10, color="#8c6d10", labelpad=8,
                )
                ax2.tick_params(axis="y", colors="#8c6d10", labelsize=9)
                ax2.yaxis.set_major_formatter(
                    mticker.FuncFormatter(lambda v, _: f"{v:,.0f}")
                )

                # Grid + spines
                ax1.grid(axis="y", linestyle="--", linewidth=0.5,
                         color="#cccccc", zorder=1)
                ax1.set_axisbelow(True)
                for sp in ("top", "right"):
                    ax1.spines[sp].set_visible(False)
                ax2.spines["top"].set_visible(False)
                ax2.spines["left"].set_visible(False)

                # Title
                ax1.set_title(
                    f"Contribution Timeline \u2014 {member_name}",
                    fontsize=13, fontweight="bold",
                    color="#1a472a", pad=12,
                )

                # Date axis
                locator = mdates.AutoDateLocator(minticks=3, maxticks=8)
                ax1.xaxis.set_major_locator(locator)
                try:
                    ax1.xaxis.set_major_formatter(
                        mdates.ConciseDateFormatter(locator)
                    )
                except AttributeError:
                    ax1.xaxis.set_major_formatter(
                        mdates.DateFormatter("%d %b\n%Y")
                    )
                fig.autofmt_xdate(rotation=30, ha="right")

                # Combined legend
                h1, l1 = ax1.get_legend_handles_labels()
                h2, l2 = ax2.get_legend_handles_labels()
                ax1.legend(
                    h1 + h2, l1 + l2,
                    loc="upper left",
                    frameon=True,
                    framealpha=0.95,
                    edgecolor="#d4af37",
                    fontsize=9,
                )

                fig.tight_layout()

                # ---------------- Render into PDF ----------------
                img_buf = io.BytesIO()
                fig.savefig(img_buf, format="png", facecolor="white")
                img_buf.seek(0)

                chart_heading = ParagraphStyle(
                    "ChartHeading",
                    parent=styles["Heading2"],
                    textColor=colors.HexColor("#1a472a"),
                    spaceBefore=18,
                    spaceAfter=10,
                )

                elements.append(
                    Paragraph("Contribution Trend Over Time", chart_heading)
                )
                elements.append(
                    Image(img_buf, width=7.0 * inch, height=3.0 * inch)
                )

        except Exception as exc:
            elements.append(
                Paragraph(
                    f"<i>(Time-series chart could not be generated: {exc})</i>",
                    styles["Normal"],
                )
            )
    # ==================================================================
    # END TIME-SERIES CHART
    # ==================================================================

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
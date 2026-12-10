import csv
import io
from datetime import datetime, timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.orm import Session
from app.models.entities import (
    BusinessValueEstimate,
    Finding,
    ModernizationAssessment,
    Recommendation,
    SLARecord,
    Tenant,
)


def build_report_payload(db: Session, tenant_id: str) -> dict:
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    findings = db.query(Finding).filter(Finding.tenant_id == tenant_id).all()
    values = db.query(BusinessValueEstimate).filter(BusinessValueEstimate.tenant_id == tenant_id).all()
    mods = db.query(ModernizationAssessment).filter(ModernizationAssessment.tenant_id == tenant_id).all()
    recs = (
        db.query(Recommendation)
        .filter(Recommendation.tenant_id == tenant_id)
        .order_by(Recommendation.priority_score.desc())
        .all()
    )
    slas = db.query(SLARecord).filter(SLARecord.tenant_id == tenant_id).all()

    total_value = sum(v.total_annual_value or 0.0 for v in values if not v.insufficient_data)
    total_hours_mo = sum(v.manual_hours_saved_monthly for v in values)
    avg_sla = round(sum(s.actual_pct for s in slas) / len(slas), 2) if slas else None
    is_sim = tenant.is_simulated if tenant else True

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "tenant_name": tenant.name if tenant else "Unknown Tenant",
        "industry": tenant.industry if tenant else "Enterprise",
        "data_classification": "SIMULATED / SYNTHETIC DATASET" if is_sim else "ACTUAL CUSTOMER DATA",
        "executive_summary": {
            "total_findings": len(findings),
            "approved_findings": sum(1 for f in findings if f.review_status == "Approved"),
            "avg_sla_pct": avg_sla,
            "total_estimated_annual_value": round(total_value, 2),
            "total_monthly_hours_recoverable": round(total_hours_mo, 1),
            "modernization_assessments_count": len(mods),
        },
        "findings": [
            {
                "title": f.title,
                "module": f.module,
                "affected_system": f.affected_system,
                "confidence": f"{f.confidence_level} ({int(f.confidence_score * 100)}%)",
                "fact_type": f.fact_type,
                "review_status": f.review_status,
                "business_impact": f.business_impact,
                "recommended_action": f.recommended_action,
            }
            for f in findings
        ],
        "value_opportunities": [
            {
                "title": v.title,
                "classification": v.value_classification,
                "annual_value": "Insufficient data to calculate" if v.insufficient_data else f"${v.total_annual_value:,.2f}",
                "hours_saved_monthly": v.manual_hours_saved_monthly,
                "methodology": v.calculation_methodology,
            }
            for v in values
        ],
        "modernization": [
            {
                "strategy": m.strategy,
                "rationale": m.strategy_rationale,
                "confidence": m.confidence_level,
            }
            for m in mods
        ],
        "roadmap": [
            {
                "priority_tier": r.priority_tier,
                "priority_score": r.priority_score,
                "title": r.title,
                "weeks_to_benefit": r.time_to_benefit_weeks,
                "status": r.status,
            }
            for r in recs[:10]
        ],
        "assumptions_and_limitations": [
            "All simulated tenant metrics represent synthetic Mainframe operational data for evaluation.",
            "Financial savings are modelled from configured labor and MSU unit rates; actual realization requires human review and CAB approval.",
            "No autonomous production JCL or scheduling modifications are performed by MIVOP.",
        ],
    }


def export_report_csv(payload: dict) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Kyndryl MIVOP Customer Value Report", payload["tenant_name"], payload["data_classification"]])
    writer.writerow(["Generated At", payload["generated_at"]])
    writer.writerow([])
    writer.writerow(["Section", "Title", "Classification/Module", "Impact/Value", "Status/Confidence", "Details"])

    for f in payload["findings"]:
        writer.writerow(["Finding", f["title"], f["module"], f["business_impact"], f["review_status"], f["recommended_action"]])
    for v in payload["value_opportunities"]:
        writer.writerow(["Business Value", v["title"], v["classification"], v["annual_value"], f"{v['hours_saved_monthly']} hrs/mo", v["methodology"]])
    for r in payload["roadmap"]:
        writer.writerow(["Roadmap", r["title"], r["priority_tier"], f"Score {r['priority_score']}", r["status"], f"{r['weeks_to_benefit']} weeks"])

    return buf.getvalue().encode("utf-8")


def export_report_pdf(payload: dict) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter, title="Kyndryl MIVOP Customer Value Report")
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("Kyndryl Mainframe Intelligence & Value Optimization Platform (MIVOP)", styles["Title"]))
    story.append(Paragraph(f"Customer Value Report — {payload['tenant_name']}", styles["Heading2"]))
    story.append(Paragraph(f"<b>Data Classification:</b> {payload['data_classification']} | <b>Generated:</b> {payload['generated_at']}", styles["Normal"]))
    story.append(Spacer(1, 12))

    es = payload["executive_summary"]
    story.append(Paragraph("Executive Summary", styles["Heading2"]))
    summary_data = [
        ["Metric", "Value"],
        ["Operational Findings Identified", str(es["total_findings"])],
        ["Human-Approved Findings", str(es["approved_findings"])],
        ["Average SLA Compliance", f"{es['avg_sla_pct']}%" if es["avg_sla_pct"] else "N/A"],
        ["Recoverable Monthly Engineering Hours", f"{es['total_monthly_hours_recoverable']} hrs/mo"],
        ["Estimated Annual Business Value (Modelled)", f"${es['total_estimated_annual_value']:,.2f}/yr"],
    ]
    t = Table(summary_data, colWidths=[260, 220])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t)
    story.append(Spacer(1, 14))

    story.append(Paragraph("Top Prioritized Recommendations", styles["Heading2"]))
    for r in payload["roadmap"][:6]:
        story.append(Paragraph(
            f"• <b>[{r['priority_tier']} | Score {r['priority_score']}]</b> {r['title']} ({r['weeks_to_benefit']}w to benefit)",
            styles["Normal"],
        ))
    story.append(Spacer(1, 12))

    story.append(Paragraph("Assumptions & Limitations", styles["Heading2"]))
    for a in payload["assumptions_and_limitations"]:
        story.append(Paragraph(f"• {a}", styles["Normal"]))

    doc.build(story)
    return buf.getvalue()

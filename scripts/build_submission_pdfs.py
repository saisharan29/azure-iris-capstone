"""Generate honest, printable submission materials; requires reportlab==4.4.0."""
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, PageBreak

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs"
INK = colors.HexColor("#172e29")
GREEN = colors.HexColor("#22634b")
STYLES = getSampleStyleSheet()
STYLES.add(ParagraphStyle(name="TitleIris", fontName="Times-Roman", fontSize=27, leading=30, textColor=INK, spaceAfter=15))
STYLES.add(ParagraphStyle(name="SectionIris", fontName="Helvetica-Bold", fontSize=12, leading=16, textColor=GREEN, spaceBefore=13, spaceAfter=7))
STYLES.add(ParagraphStyle(name="BodyIris", fontName="Helvetica", fontSize=9.5, leading=14, textColor=INK, spaceAfter=8, alignment=TA_LEFT))
STYLES.add(ParagraphStyle(name="CellIris", fontName="Helvetica", fontSize=8.5, leading=12, textColor=INK))


def p(text, style="BodyIris"):
    return Paragraph(escape(text), STYLES[style])


def table(rows, widths):
    t = Table([[p(str(x), "CellIris") for x in row] for row in rows], colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e5e9dd")),
                          ("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                          ("TOPPADDING", (0, 0), (-1, -1), 8), ("LINEBELOW", (0, 0), (-1, -1), .4, colors.HexColor("#c9d0c3"))]))
    return t


def footer(canvas, doc):
    canvas.setStrokeColor(colors.HexColor("#c9d0c3"))
    canvas.line(42, 37, A4[0] - 42, 37)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(INK)
    canvas.drawString(42, 24, "ECE Paris | Iris capstone | Updated 1 December 2026")
    canvas.drawRightString(A4[0] - 42, 24, str(doc.page))


def build(name, story):
    SimpleDocTemplate(str(OUT / name), pagesize=A4, rightMargin=42, leftMargin=42,
                      topMargin=42, bottomMargin=50, title=name.replace("-", " "),
                      author="Ashwini Pillanna; Patel Ayushiben Vijaybhai; Sai sharan Kolluru").build(story, onFirstPage=footer, onLaterPages=footer)


def main():
    cost = [p("Project cost report", "TitleIris"), p("DRAFT - complete with real D15 costs and post-defence deletion evidence."),
            p("Ashwini Pillanna / Patel Ayushiben Vijaybhai / Sai sharan Kolluru"),
            p("We use Azure for Students in Spain Central. Our project limit is US$25 and our target is below US$5. Cosmos Free Tier and the project budget were created on 30 November."),
            table([["Service", "15-day allowance", "Assumption"],
                   ["Functions / Container Apps / Event Grid", "$0.50", "Small workload, zero idle replicas"],
                   ["Storage and static site", "$0.20", "Small files, few transactions"],
                   ["Cosmos DB Free Tier", "$0.00", "Free Tier enabled; 400 shared RU/s"],
                   ["Logs / Application Insights", "$0.50", "Low traffic; 0.2 GB/day cap"],
                   ["Scheduled alert", "$0.50", "One 15-minute rule"],
                   ["Contingency", "$1.30", "Grant and usage variation"],
                   ["Planning total", "$3.00", "Estimate, not a quoted or measured bill"]], [205, 95, 211]),
            p("Budget controls", "SectionIris"),
            p("We created a EUR22 group budget with 20%, 50%, 80% alerts. At the ECB rate of 1.0894 USD/EUR on 30 November, this is about US$23.97. Tags: projet=dscc, equipe=iris-ece. Alerts do not stop spending. We check the combined November and December project costs."),
            p("Actual cost on D15", "SectionIris"),
            p("D15 is not yet available. The initial budget read-back showed EUR0, before billing caught up; this is not our final cost. We must attach the D15 Cost Analysis filtered on projet=dscc and explain the gap from our estimate."),
            p("Gap and explanation", "SectionIris"),
            p("Pending actual cost. Subtract the estimate in the same currency; explain usage, free-grant and service differences. Record any currency conversion source and date."),
            p("Deletion proof after the defence", "SectionIris"),
            p("Pending. Attach az group exists = false and az group list -o table. Check for project-owned DefaultResourceGroup leftovers. Record deletion date; no project resources should remain active 48 hours after defence.")]
    build("cost-report-draft.pdf", cost)
    guide = [p("Iris capstone\nSubmission guide", "TitleIris"),
             p("Ashwini Pillanna / Patel Ayushiben Vijaybhai / Sai sharan Kolluru"),
             p("Repository: https://github.com/saisharan29/azure-iris-capstone"),
             p("What you need to submit", "SectionIris"),
             table([["Deliverable", "Contents", "Remaining evidence"],
                    ["D1 Repository", "model, api, functions, web, workflows, infra, docs", "Prepared; live evidence included"],
                    ["D2 README", "Architecture, metrics, deploy steps, messages, KQL and restrictions", "Prepared with actual screenshots"],
                    ["D3 Cost report", "One-page estimate, actual cost, gap and cleanup", "D15 cost and deletion proof"],
                    ["D4 Time log", "Date, member, task, duration, blocker; member totals", "Actual student work sessions"],
                    ["D5 Video", "4:50 edited drafts prepared", "Final screen recording and team narration postponed"],
                    ["D6 Defence", "Ten-minute talk and five-minute Q&A", "Each member presents and answers cross-topic questions"]], [85, 235, 191]),
             p("Deployed implementation", "SectionIris"),
             p("Reproducible Iris model, four-endpoint FastAPI service, non-root multi-stage image, validation dispatcher, queue worker with idempotent output persistence, recent-results function, chart dashboard, OIDC workflows, Azure setup and cleanup scripts."),
             p("Measured model results", "SectionIris"),
             p("120 training and 30 held-out test rows, seed 42. Accuracy 0.9333 and macro-F1 0.9333 versus baseline 0.3333 and 0.1667. Model version 1.0.0, 1,668 bytes. UCI Iris: CC BY 4.0."),
             p("Evidence boundary", "SectionIris"),
             p("Azure verification: valid result in 18.68 seconds, rejected invalid input, five failed poison attempts, automatic dashboard update, three KQL results, fired alert and zero idle replicas. D15 costs, student hours, the requested final recording and post-defence deletion remain open."),
             PageBreak(), p("Deployment and evidence", "TitleIris"),
             p("Sequence", "SectionIris"),
             p("1. Sign in to the existing Azure for Students subscription. Inspect allowed regions and Flex availability. Fill ignored infra/config.json."),
             p("2. Ensure CI is green and the GHCR image is publicly pullable. Set the production environment reviewer. Run infra/manage.py bootstrap as owner."),
             p("3. Run GitHub Deploy, approve production, then run finalize to connect Event Grid. Do not create the Event Grid endpoint before the function exists."),
             p("4. Run demo for valid and invalid uploads. Run poison once to demonstrate five failed attempts and a real error alert. Allow time for log ingestion and 15-minute alert evaluation."),
             p("Evidence captured; final recording postponed", "SectionIris"),
             p("Cloud screenshots and selected JSON are in docs/screenshots and docs/evidence. Two 4:50 edited drafts were delivered separately, including no captions. The revised spoken guide is docs/demo-spoken-script.txt. The team will control the screen recorder and add its own voice afterwards. Inbox receipt is not independently checked. D15 cost and deletion proof remain due later."),
             p("Grading", "SectionIris"),
             table([["Criterion", "Points"], ["ML and API", "4"], ["Event-driven pipeline", "4"],
                    ["Persistence and dashboard", "2"], ["Observability", "3"], ["CI/CD and security", "3"],
                    ["Costs and student account compliance", "2"], ["Documentation, demo and defence", "2"]], [420, 91]),
             p("Safety and cleanup", "SectionIris"),
             p("No VM, GPU or Kubernetes. Do not upgrade the subscription. Budget alerts are not a spending cutoff. Keep resources for the defence, then delete only the project group, verify deletion and check project-owned leftovers. Committed secret: -2; exceeding $25: -2; resources active 48h after defence: -1.")]
    build("submission-guide.pdf", guide)
    notes = [p("Defence and recording notes", "TitleIris"), p("Ten-minute presentation + five-minute questions"),
             p("Ashwini Pillanna | 0:00-3:00", "SectionIris"),
             p("Introduce the flow. Explain Iris attribution, four features, seed, separate test set, train-only scaling, logistic regression and baseline. Present both metrics and the small-test-set limitation."),
             p("Patel Ayushiben Vijaybhai | 3:00-6:00", "SectionIris"),
             p("Demonstrate valid input and automatic dashboard refresh. Show invalid rejection and poison behavior. Explain at-least-once delivery, blob name + ETag identity, create-only output and retry repair of metadata."),
             p("Sai sharan Kolluru | 6:00-8:30", "SectionIris"),
             p("Show CI, OIDC identity and approved deployment. Explain why the owner assigns roles. Show custom metrics, KQL and the fired alert. Present the actual region and student subscription restrictions."),
             p("Team | 8:30-10:00", "SectionIris"),
             p("Show actual costs, budget and scale-to-zero evidence. Explain cleanup after defence. Do not claim cloud observations before measuring them."),
             p("Questions everyone should answer", "SectionIris"),
             p("Why a queue? Durable decoupling and retries. Why no AKS? Forbidden and unnecessary. Is this exactly-once? No; computations may duplicate, persisted results are idempotent. What if DB fails? Retry uses the committed output. What if the blob changes? ETag check fails; the new version has a new event."),
             p("Security and cost questions", "SectionIris"),
             p("OIDC exchanges short-lived workload tokens; the subject must match production. Contributor is group-scoped and cannot assign roles. CORS is not authentication. Budget alerts do not stop spend. Scale-to-zero reduces idle cost but adds cold starts."),
             PageBreak(), p("Five-minute video plan", "TitleIris"),
             table([["Time", "On screen"], ["0:00-0:30", "Team and architecture"], ["0:30-1:10", "Green CI, approved deployment, /version commit"],
                    ["1:10-2:00", "Valid upload, output and dashboard within one minute"], ["2:00-2:30", "Invalid upload and rejection reason"],
                    ["2:30-3:15", "Five failures and poison queue evidence"], ["3:15-4:10", "Application Insights, KQL results, fired alert/email"],
                    ["4:10-4:40", "Zero replicas, budget and costs"], ["4:40-5:00", "Repository, documentation and close"]], [100, 411]),
             p("Preparation", "SectionIris"),
             p("The team postponed the final recording. A 4:50 edited draft and a no-caption alternate already exist; the revised spoken guide is docs/demo-spoken-script.txt. Record the actual Azure deployment at readable resolution, with project tabs ready and unique upload filenames. Describe earlier poison/alert evidence as earlier tests. The user starts and stops the recorder, then adds narration afterwards."),
             p("Files to keep with the submission", "SectionIris"),
             p("README, model metrics, architecture diagram, cost report with D15 screenshot, genuine time log, cloud evidence images and accessible video link. The teacher must be able to access the repository and video."),
             p("Read the code before presenting", "SectionIris"),
             p("The project was prepared with AI assistance. Each team member should understand the implementation, verify every claimed result and follow the course's attribution rules. Suggested speaking allocations are not fabricated work-session records.")]
    build("defence-notes.pdf", notes)
    print("Created cost report, submission guide and defence notes PDFs.")


if __name__ == "__main__":
    main()

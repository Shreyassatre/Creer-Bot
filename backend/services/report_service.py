import io
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for server use
import matplotlib.pyplot as plt
from fpdf import FPDF
import tempfile
import os

class PDFReport(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, 'Career AI - Personalized Guidance Report', 0, 1, 'C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

class ReportService:
    def create_charts(self, profile):
        """Generates charts and returns them as in-memory image buffers."""
        charts = {}
        
        # 1. Pie Chart: Profile Composition
        labels = ['Interests', 'Strengths', 'Values', 'Hobbies']
        sizes = [
            len(profile.get('interests', []) or []),
            len(profile.get('strengths', []) or []),
            len(profile.get('values', []) or []),
            len(profile.get('hobbies', []) or [])
        ]
        # Avoid creating an empty chart which would cause an error
        if sum(sizes) == 0:
            sizes = [1, 1, 1, 1] # Use dummy data if profile is empty

        plt.figure(figsize=(6, 4))
        plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=140, colors=['#6c5ce7', '#00b894', '#fdcb6e', '#0984e3'])
        plt.title('Detected Profile Dimensions')
        
        pie_buf = io.BytesIO()
        plt.savefig(pie_buf, format='png', bbox_inches='tight')
        pie_buf.seek(0)
        charts['pie'] = pie_buf
        plt.close()

        # 2. Bar Chart: Top Career Matches
        careers = sorted(profile.get('career_suggestions', []), key=lambda x: x.get('match_score', 0), reverse=True)[:5]
        if careers:
            names = [c.get('career_path', 'N/A') for c in careers]
            scores = [c.get('match_score', 0) * 100 for c in careers]
            
            plt.figure(figsize=(8, 4))
            plt.barh(names, scores, color='#6c5ce7')
            plt.xlabel('Match Confidence (%)')
            plt.title('Top Career Matches (from chat)')
            plt.xlim(0, 100)
            plt.gca().invert_yaxis() # Highest score at top
            
            bar_buf = io.BytesIO()
            plt.savefig(bar_buf, format='png', bbox_inches='tight')
            bar_buf.seek(0)
            charts['bar'] = bar_buf
            plt.close()
            
        return charts

    # --- CORRECTED METHOD ---
    def generate_pdf(self, profile, report_content: dict):
        pdf = PDFReport()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)

        # Helper to safely encode text for FPDF
        def write_text(text):
            return str(text).encode('latin-1', 'replace').decode('latin-1')

        # -- Title and Intro from LLM --
        pdf.set_font('Arial', 'B', 18)
        pdf.cell(0, 10, f"Analysis for {report_content.get('student_name', 'Student')}", 0, 1, 'L')
        pdf.set_font('Arial', '', 11)
        pdf.multi_cell(0, 6, write_text(report_content.get('introduction', '')))
        pdf.ln(8)

        # --- VISUAL DASHBOARD SECTION (THE FIX) ---
        pdf.add_page()
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, 'Visual Profile Dashboard', 0, 1)
        
        # Generate and embed charts
        charts = self.create_charts(profile)
        
        # Use temp files to save and embed images
        with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp_pie:
            tmp_pie.write(charts['pie'].getvalue())
            tmp_pie_path = tmp_pie.name
        
        # Place Pie Chart
        pdf.image(tmp_pie_path, x=15, y=pdf.get_y(), w=80)
        os.unlink(tmp_pie_path) # Clean up temp file
        
        if 'bar' in charts:
            with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp_bar:
                tmp_bar.write(charts['bar'].getvalue())
                tmp_bar_path = tmp_bar.name
            
            # Place Bar Chart next to Pie Chart
            pdf.image(tmp_bar_path, x=105, y=pdf.get_y(), w=90)
            os.unlink(tmp_bar_path)
        
        pdf.ln(80) # Add space after the charts
        
        # -- Profile Summary Section from LLM --
        summary = report_content.get('profile_summary', {})
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 10, 'Your Personalized Profile', 0, 1)
        pdf.set_font('Arial', 'I', 11)
        pdf.multi_cell(0, 6, write_text(summary.get('narrative', '')))
        pdf.ln(4)
        
        def print_tags(label, items):
            if items:
                pdf.set_font('Arial', 'B', 11)
                pdf.write(5, f"{label}: ")
                pdf.set_font('Arial', '', 11)
                pdf.write(5, write_text(", ".join(items)))
                pdf.ln(6)
        
        print_tags("Key Interests", summary.get('interests'))
        print_tags("Identified Strengths", summary.get('strengths'))
        print_tags("Preferred Work Style", summary.get('work_style'))
        pdf.ln(8)
        
        # -- Career Recommendations from LLM --
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, 'In-Depth Career Recommendations', 0, 1)

        for career in report_content.get('career_recommendations', [])[:2]:
            pdf.add_page()
            pdf.set_font('Arial', 'B', 14)
            pdf.cell(0, 8, f"{career.get('career_path')} (Match: {career.get('match_score', 'N/A')})")
            pdf.ln(10)

            # ... (The rest of the text generation from the previous step is correct)
            pdf.set_font('Arial', 'B', 12)
            pdf.cell(0, 8, "Why It's a Great Fit", 0, 1)
            pdf.set_font('Arial', '', 11)
            pdf.multi_cell(0, 6, write_text(career.get('why_it_fits', '')))
            pdf.ln(6)
            
            pdf.set_font('Arial', 'B', 12)
            pdf.cell(0, 8, "Your Preparation Roadmap", 0, 1)
            for step in career.get('preparation_roadmap', []):
                pdf.set_font('Arial', 'B', 11)
                pdf.multi_cell(0, 6, write_text(f"• {step.get('step_title', '')}"))
                pdf.set_font('Arial', '', 11)
                pdf.multi_cell(0, 6, write_text(f"  {step.get('details', '')}"))
                pdf.ln(3)
            
            pdf.set_font('Arial', 'B', 12)
            pdf.cell(0, 8, "Key Learning Resources", 0, 1)
            for res in career.get('key_resources', []):
                pdf.multi_cell(0, 6, write_text(f"• {res.get('name')}: {res.get('description')}"))
            pdf.ln(6)

        # -- Concluding Remarks --
        pdf.add_page()
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, 'Your Journey Forward', 0, 1)
        pdf.set_font('Arial', '', 12)
        pdf.multi_cell(0, 7, write_text(report_content.get('concluding_remarks', '')))
        
        # Output to bytes
        return pdf.output(dest='S').encode('latin-1')
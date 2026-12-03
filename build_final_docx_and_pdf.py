import os
import re
import sys
from pathlib import Path
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
import pypdf
import win32com.client

print("=" * 80)
print("ASSEMBLING FINAL RESEARCH REPORT (DOCX & PDF)")
print("=" * 80)

# Directory paths
base_dir = Path("reports/final_report")
vis_dir = Path("visualizations")
models_vis_dir = Path("visualizations/models")
report_fig_dir = Path("visualizations/report_figures")

doc = docx.Document()

# Configure Page Setup (A4, 1-inch margins)
section = doc.sections[0]
section.page_width = Inches(8.27)
section.page_height = Inches(11.69)
section.top_margin = Inches(1.0)
section.bottom_margin = Inches(1.0)
section.left_margin = Inches(1.0)
section.right_margin = Inches(1.0)

# Configure Header & Footer
header = section.header
hp = header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
hrun = hp.add_run("RouteRanker: Multi-City Transit Analytics Across Eight Indian Networks")
hrun.font.name = "Calibri"
hrun.font.size = Pt(8.5)
hrun.font.color.rgb = RGBColor(120, 144, 156)

footer = section.footer
fp = footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
frun = fp.add_run("Research Report  |  Data Visualization & Analysis of Public Transit")
frun.font.name = "Calibri"
frun.font.size = Pt(8.5)
frun.font.color.rgb = RGBColor(120, 144, 156)

# Configure Default Normal Style
normal_style = doc.styles['Normal']
normal_style.font.name = 'Calibri'
normal_style.font.size = Pt(11)
normal_style.font.color.rgb = RGBColor(33, 33, 33)
normal_style.paragraph_format.line_spacing = 1.15
normal_style.paragraph_format.space_after = Pt(5)

# Helper function to add page numbers via XML
def add_page_number_to_section(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run("  |  Page ")
    run.font.name = "Calibri"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(120, 144, 156)
    fldSimple = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls('w'))
    p._p.append(fldSimple)

add_page_number_to_section(section)

# Helper for cell shading
def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

# Helper for cell borders
def set_cell_margins_and_borders(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>\n'
        f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>\n'
        f'  <w:left w:val="none"/>\n'
        f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>\n'
        f'  <w:right w:val="none"/>\n'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)

# Image mapping dictionary
image_map = {
    # Conceptual figures
    "fig01_pipeline_workflow.png": "visualizations/report_figures/fig01_pipeline_workflow.png",
    "fig02_gtfs_er_diagram.png": "visualizations/report_figures/fig02_gtfs_er_diagram.png",
    "fig03_india_transit_systems_map.png": "visualizations/report_figures/fig03_india_transit_systems_map.png",
    "fig04_pune_stop_connectivity_map.png": "visualizations/report_figures/fig04_pune_stop_connectivity_map.png",
    "fig05_pune_route_trajectories_map.png": "visualizations/report_figures/fig05_pune_route_trajectories_map.png",
    "fig06_kmeans_concept.png": "visualizations/report_figures/fig06_kmeans_concept.png",
    "fig07_dbscan_concept.png": "visualizations/report_figures/fig07_dbscan_concept.png",
    "fig08_jaccard_concept.png": "visualizations/report_figures/fig08_jaccard_concept.png",
    # Exploratory analysis figures
    "01_trip_count_distribution.png": "visualizations/01_trip_count_distribution.png",
    "02_stop_count_distribution.png": "visualizations/02_stop_count_distribution.png",
    "03_route_length_distribution.png": "visualizations/03_route_length_distribution.png",
    "04_scheduled_trips_by_hour_distribution.png": "visualizations/04_scheduled_trips_by_hour_distribution.png",
    "05_service_span_hours_distribution.png": "visualizations/05_service_span_hours_distribution.png",
    "06_categorical_city_and_methods.png": "visualizations/06_categorical_city_and_methods.png",
    "07_hourly_scheduled_service_combined.png": "visualizations/07_hourly_scheduled_service_combined.png",
    "08_hourly_service_by_city_facets.png": "visualizations/08_hourly_service_by_city_facets.png",
    "09_time_period_shares_by_city.png": "visualizations/09_time_period_shares_by_city.png",
    "10_top_routes_trip_and_stop_counts.png": "visualizations/10_top_routes_trip_and_stop_counts.png",
    "11_scatter_trips_vs_length_and_stops.png": "visualizations/11_scatter_trips_vs_length_and_stops.png",
    "12_route_overlap_distribution.png": "visualizations/12_route_overlap_distribution.png",
    "13_low_activity_candidates_breakdown.png": "visualizations/13_low_activity_candidates_breakdown.png",
    "14_correlation_heatmap_overall.png": "visualizations/14_correlation_heatmap_overall.png",
    "15_correlation_heatmaps_per_city.png": "visualizations/15_correlation_heatmaps_per_city.png",
    "16_scatter_strongest_and_weakest_pairs.png": "visualizations/16_scatter_strongest_and_weakest_pairs.png",
    "17_data_quality_outlier_boxplots.png": "visualizations/17_data_quality_outlier_boxplots.png",
    # Machine learning figures
    "kmeans_k_evaluation_metrics.png": "visualizations/models/kmeans_k_evaluation_metrics.png",
    "kmeans_pca_scatter.png": "visualizations/models/kmeans_pca_scatter.png",
    "kmeans_cluster_profiles_bar.png": "visualizations/models/kmeans_cluster_profiles_bar.png",
    "kmeans_cluster_key_features_boxplot.png": "visualizations/models/kmeans_cluster_key_features_boxplot.png",
    "kmeans_routes_length_vs_trips_scatter.png": "visualizations/models/kmeans_routes_length_vs_trips_scatter.png",
    "kmeans_cluster_by_city_composition.png": "visualizations/models/kmeans_cluster_by_city_composition.png",
    "dbscan_k_distance_plot.png": "visualizations/models/dbscan_k_distance_plot.png",
    "dbscan_parameter_grid_curves.png": "visualizations/models/dbscan_parameter_grid_curves.png",
    "dbscan_noise_vs_core_boxplots.png": "visualizations/models/dbscan_noise_vs_core_boxplots.png",
    "dbscan_pca_scatter.png": "visualizations/models/dbscan_pca_scatter.png",
    "kmeans_vs_dbscan_comparison.png": "visualizations/models/kmeans_vs_dbscan_comparison.png",
    "classification_confusion_and_importance.png": "visualizations/models/classification_confusion_and_importance.png"
}

# Ordered list of files to assemble
report_files = [
    "front_matter.md",
    "chapter_01_introduction.md",
    "chapter_02_data_methodology_overview.md",
    "chapter_03_data_collection.md",
    "chapter_04_data_understanding_quality.md",
    "chapter_05_feature_engineering.md",
    "chapter_06_exploratory_analysis_visualization.md",
    "chapter_07_data_preprocessing.md",
    "chapter_08_python_libraries.md",
    "chapter_09_machine_learning_methods.md",
    "chapter_10_kmeans_results_calculations.md",
    "chapter_11_dbscan_results_calculations.md",
    "chapter_12_algorithm_comparison.md",
    "chapter_13_supervised_classification_results.md",
    "chapter_14_discussion.md",
    "chapter_15_assumptions_limitations.md",
    "chapter_16_conclusion_future_work.md",
    "references.md",
    "appendices.md"
]

def add_formatted_table(doc, table_lines):
    # Parse markdown table lines
    header_line = table_lines[0]
    data_lines = [l for l in table_lines[2:] if '|' in l]
    
    headers = [c.strip() for c in header_line.split('|')[1:-1]]
    rows = [[c.strip() for c in l.split('|')[1:-1]] for l in data_lines]
    
    if not headers or not rows:
        return
        
    num_cols = len(headers)
    table = doc.add_table(rows=len(rows) + 1, cols=num_cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    
    # Format Header Row
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = h
        set_cell_background(hdr_cells[i], "1A237E")
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs:
            r.font.bold = True
            r.font.size = Pt(8.5)
            r.font.color.rgb = RGBColor(255, 255, 255)
            
    # Format Data Rows
    for r_idx, row_data in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        bg_color = "F8F9FA" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data[:num_cols]):
            clean_val = val.replace('**', '').replace('`', '').replace('$', '')
            row_cells[c_idx].text = clean_val
            set_cell_background(row_cells[c_idx], bg_color)
            set_cell_margins_and_borders(row_cells[c_idx])
            p = row_cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if re.search(r'^-?\d+(\.\d+)?%?$', clean_val.replace(',', '')) else WD_ALIGN_PARAGRAPH.LEFT
            for r in p.runs:
                r.font.size = Pt(8.5)
                if '**' in val:
                    r.font.bold = True
                    
    doc.add_paragraph()  # Spacing after table

def parse_markdown_to_docx(doc, md_text, is_first_file=False):
    lines = md_text.split('\n')
    i = 0
    in_code_block = False
    code_lines = []
    in_table = False
    table_lines = []
    
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        
        # Code block handling
        if stripped.startswith('```'):
            if in_code_block:
                in_code_block = False
                # Add code box
                full_code = '\n'.join(code_lines)
                
                # Check if this was a diagram block
                img_found = None
                for img_key, img_path in image_map.items():
                    if img_key in full_code:
                        img_found = img_path
                        break
                        
                if img_found and os.path.exists(img_found):
                    # Add Image
                    p_img = doc.add_paragraph()
                    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    run_img = p_img.add_run()
                    run_img.add_picture(img_found, width=Inches(5.85))
                else:
                    # Render regular code block
                    p_code = doc.add_paragraph()
                    p_code.paragraph_format.left_indent = Inches(0.4)
                    p_code.paragraph_format.space_before = Pt(4)
                    p_code.paragraph_format.space_after = Pt(4)
                    run_code = p_code.add_run(full_code)
                    run_code.font.name = 'Consolas'
                    run_code.font.size = Pt(8.5)
                    run_code.font.color.rgb = RGBColor(38, 50, 56)
                code_lines = []
            else:
                in_code_block = True
                code_lines = []
            i += 1
            continue
            
        if in_code_block:
            code_lines.append(line)
            i += 1
            continue
            
        # Table handling
        if '|' in stripped and ('|' in lines[min(i+1, len(lines)-1)] or in_table):
            if not in_table:
                in_table = True
                table_lines = [stripped]
            else:
                table_lines.append(stripped)
            i += 1
            continue
        elif in_table:
            in_table = False
            add_formatted_table(doc, table_lines)
            table_lines = []
            # do not continue, process current line
            
        # Empty lines
        if not stripped:
            i += 1
            continue
            
        # Headings
        if stripped.startswith('# '):
            if not is_first_file:
                doc.add_page_break()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(16)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(stripped[2:])
            run.font.name = 'Calibri'
            run.font.size = Pt(18)
            run.font.bold = True
            run.font.color.rgb = RGBColor(26, 35, 126)  # Deep Navy #1A237E
            i += 1
            continue
            
        if stripped.startswith('## '):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(13)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(stripped[3:])
            run.font.name = 'Calibri'
            run.font.size = Pt(13.5)
            run.font.bold = True
            run.font.color.rgb = RGBColor(40, 53, 147)  # Indigo #283593
            i += 1
            continue
            
        if stripped.startswith('### '):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(9)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(stripped[4:])
            run.font.name = 'Calibri'
            run.font.size = Pt(11.5)
            run.font.bold = True
            run.font.color.rgb = RGBColor(57, 73, 171)  # Blue #3949AB
            i += 1
            continue
            
        # Blockquote handling
        if stripped.startswith('> '):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.4)
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(4)
            run = p.add_run(stripped[2:])
            run.font.italic = True
            run.font.size = Pt(10)
            run.font.color.rgb = RGBColor(69, 90, 100)
            i += 1
            continue
            
        # Bullet list
        if stripped.startswith('* ') or stripped.startswith('- '):
            p = doc.add_paragraph(style='List Bullet')
            p.paragraph_format.space_after = Pt(3)
            content = stripped[2:]
            format_inline_markdown(p, content)
            i += 1
            continue
            
        # Numbered list
        m_num = re.match(r'^(\d+)\.\s+(.*)', stripped)
        if m_num:
            p = doc.add_paragraph(style='List Number')
            p.paragraph_format.space_after = Pt(3)
            content = m_num.group(2)
            format_inline_markdown(p, content)
            i += 1
            continue
            
        # Normal paragraph
        p = doc.add_paragraph()
        format_inline_markdown(p, stripped)
        i += 1
        
    if in_table and table_lines:
        add_formatted_table(doc, table_lines)

def format_inline_markdown(paragraph, text):
    # Regex pattern to match bold (**), inline code (`), and math ($)
    pattern = re.compile(r'(\*\*.*?\*\*|`.*?`|\$.*?\$|\[.*?\]\(.*?\))')
    parts = pattern.split(text)
    
    for part in parts:
        if not part:
            continue
        if part.startswith('**') and part.endswith('**'):
            run = paragraph.add_run(part[2:-2])
            run.font.bold = True
        elif part.startswith('`') and part.endswith('`'):
            run = paragraph.add_run(part[1:-1])
            run.font.name = 'Consolas'
            run.font.size = Pt(9.5)
            run.font.color.rgb = RGBColor(194, 24, 91)
        elif part.startswith('$') and part.endswith('$'):
            # Math formatted cleanly
            clean_math = part[1:-1].replace('\\mathbf', '').replace('\\text', '').replace('\\', '')
            clean_math = clean_math.replace('{', '').replace('}', '').replace('pm', '±')
            run = paragraph.add_run(clean_math)
            run.font.name = 'Cambria Math'
            run.font.italic = True
        elif part.startswith('[') and '](' in part and part.endswith(')'):
            m_link = re.match(r'\[(.*?)\]\((.*?)\)', part)
            if m_link:
                run = paragraph.add_run(m_link.group(1))
                run.font.color.rgb = RGBColor(21, 101, 192)
                run.font.underline = True
            else:
                paragraph.add_run(part)
        else:
            paragraph.add_run(part)

# Assemble all files
print("Reading and appending markdown chapters...")
for idx, fname in enumerate(report_files):
    fpath = base_dir / fname
    if not fpath.exists():
        print(f"WARNING: File {fname} not found!")
        continue
    print(f"  Adding [{idx+1}/{len(report_files)}] {fname}...")
    with open(fpath, "r", encoding="utf-8") as f:
        md_content = f.read()
    parse_markdown_to_docx(doc, md_content, is_first_file=(idx == 0))

# Save DOCX
docx_path = base_dir / "RouteRanker_Research_Report.docx"
doc.save(str(docx_path))
print(f"\nSUCCESS: Assembled DOCX saved to {docx_path} ({docx_path.stat().st_size / 1024:.1f} KB)")

# Convert to PDF via Word COM
pdf_path = base_dir / "RouteRanker_Research_Report.pdf"
print(f"Converting DOCX to PDF via Microsoft Word COM...")

word = win32com.client.Dispatch("Word.Application")
word.Visible = False
word.DisplayAlerts = 0

try:
    doc_com = word.Documents.Open(os.path.abspath(str(docx_path)))
    # 17 is wdFormatPDF
    doc_com.SaveAs(os.path.abspath(str(pdf_path)), FileFormat=17)
    doc_com.Close()
    print(f"SUCCESS: PDF exported to {pdf_path} ({pdf_path.stat().st_size / 1024:.1f} KB)")
except Exception as e:
    print(f"ERROR during Word COM PDF export: {e}")
finally:
    word.Quit()

# Audit PDF Pages
reader = pypdf.PdfReader(str(pdf_path))
total_pages = len(reader.pages)
print("\n" + "=" * 80)
print(f"FINAL AUDIT: TOTAL REPORT PDF PAGE COUNT = {total_pages} PAGES")
print("=" * 80)
if total_pages >= 40:
    print(f"PASS: Page count requirement met ({total_pages} >= 40 pages).")
else:
    print(f"ATTENTION: Page count is {total_pages} (< 40 pages). Expansion needed!")

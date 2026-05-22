import os
import sys
import re
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

def create_report_word(md_path: str, output_path: str):
    """
    Generate a consultant-style Word proposal document from a Markdown report.
    """
    if not os.path.exists(md_path):
        print(f"[Error] Source file not found: {md_path}")
        return

    with open(md_path, 'r', encoding='utf-8') as f:
        md_text = f.read()

    # 建立 Word 文件 (因為套用範本的 XML 相容性可能影響後續無頭 PDF 轉檔，所以這裡先直接新建)
    doc = Document()

    # --- 1. 建立封面 ---
    doc.add_paragraph()
    doc.add_paragraph()
    doc.add_paragraph()
    
    title = doc.add_heading('AWS Cloud Solution Proposal', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph()
    subtitle = doc.add_paragraph('Architecture Assessment & Service Recommendations')
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.runs[0].font.size = Pt(18)
    
    # Add spacing for cover page
    for _ in range(10):
        doc.add_paragraph()
    
    # Placeholder for date or company name
    footer_para = doc.add_paragraph('AWS Solution Proposal')
    footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_page_break()

    # --- 2. Table of Contents ---
    # In Word, a dynamic TOC requires xml / field codes.
    # Insert a standard Word TOC field code.
    toc_heading = doc.add_heading('Table of Contents', level=1)
    toc_heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    from docx.oxml.ns import qn
    
    paragraph = doc.add_paragraph()
    run = paragraph.add_run()
    
    fldChar1 = doc.part.element.makeelement(qn('w:fldChar'))
    fldChar1.set(qn('w:fldCharType'), 'begin')
    run._r.append(fldChar1)

    instrText = doc.part.element.makeelement(qn('w:instrText'))
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = 'TOC \\o "1-3" \\h \\z \\u'
    run._r.append(instrText)

    fldChar2 = doc.part.element.makeelement(qn('w:fldChar'))
    fldChar2.set(qn('w:fldCharType'), 'separate')
    run._r.append(fldChar2)

    fldChar3 = doc.part.element.makeelement(qn('w:fldChar'))
    fldChar3.set(qn('w:fldCharType'), 'end')
    run._r.append(fldChar3)
    
    doc.add_page_break()

    # --- 3. 簡易 Markdown 解析器 (過濾 Emoji/Icon) ---
    import emoji

    def clean_text(text: str) -> str:
        # 去除常見的 Emoji 符號
        return emoji.replace_emoji(text, replace='')
    lines = md_text.split('\n')
    
    in_table = False
    table_data = []

    def flush_table():
        if table_data and len(table_data) > 1:
            # 建立表格
            rows = len(table_data)
            cols = len(table_data[0])
            table = doc.add_table(rows=rows, cols=cols)
            table.style = 'Table Grid'
            
            for r_idx, row_data in enumerate(table_data):
                for c_idx, cell_text in enumerate(row_data):
                    if c_idx < cols: # 避免分隔線影響列數不均
                        cell = table.cell(r_idx, c_idx)
                        cell.text = clean_text(cell_text.strip())
                        # 表頭加粗
                        if r_idx == 0:
                            for paragraph in cell.paragraphs:
                                for run in paragraph.runs:
                                    run.font.bold = True
            doc.add_paragraph()
        table_data.clear()

    for line in lines:
        line_stripped = line.strip()

        # 表格處理
        if line_stripped.startswith('|') and line_stripped.endswith('|'):
            in_table = True
            # 跳過 markdown 表格分隔線
            if re.match(r'^\|[\s\-\:]+\|$', line_stripped.replace('|', '').replace('-', '').replace(':', '').replace(' ', '')):
                continue
            
            cells = [cell for cell in line_stripped.split('|')][1:-1]
            table_data.append(cells)
            continue
        else:
            if in_table:
                flush_table()
                in_table = False

        if not line_stripped:
            continue

        # 標題處理
        if line_stripped.startswith('# '):
            doc.add_heading(clean_text(line_stripped[2:]).strip(), level=1)
        elif line_stripped.startswith('## '):
            doc.add_heading(clean_text(line_stripped[3:]).strip(), level=2)
        elif line_stripped.startswith('### '):
            doc.add_heading(clean_text(line_stripped[4:]).strip(), level=3)
        elif line_stripped.startswith('#### '):
            doc.add_heading(clean_text(line_stripped[5:]).strip(), level=4)
        
        # 列表處理
        elif line_stripped.startswith('- ') or line_stripped.startswith('* '):
            p = doc.add_paragraph(clean_text(line_stripped[2:]).strip())
            # 取代原本的 'List Bullet'，因為中文範本內可能沒有這個樣式，改以純文字加上縮排
            p.paragraph_format.left_indent = Pt(14)
            p.runs[0].text = "• " + p.runs[0].text
        
        # 粗體前綴 (例如： **場景說明：**)
        elif line_stripped.startswith('**') and '**' in line_stripped[2:]:
            p = doc.add_paragraph()
            parts = line_stripped.split('**')
            for i, part in enumerate(parts):
                run = p.add_run(clean_text(part).strip() if i % 2 == 0 else clean_text(part))
                if i % 2 != 0:  # 奇數部分是被 ** 包圍的文字
                    run.bold = True
        
        # 一般段落
        else:
            doc.add_paragraph(clean_text(line_stripped).strip())

    # 如果檔案結尾是表格
    if in_table:
        flush_table()

    # --- 3. 儲存檔案 ---
    # 確保輸出目錄存在
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc.save(output_path)
    print(f"[Success] Word 報告已產出至: {output_path}")

    # --- 4. 轉換 PDF (使用 libreoffice) ---
    try:
        # LibreOffice 可以無頭模式將 docx 轉成 pdf，這是在 Linux 環境最可靠的方法
        pdf_output_path = output_path.replace('.docx', '_from_word.pdf')
        print(f"嘗試將 Word 轉為 PDF: {pdf_output_path}")
        os.system(f"libreoffice --headless --convert-to pdf '{output_path}' --outdir '{os.path.dirname(output_path)}'")
        
        # libreoffice 轉出來的檔名可能會固定把附檔名改為 pdf，我們把它重命名為我們要的 _from_word.pdf
        expected_pdf = output_path.replace('.docx', '.pdf')
        if os.path.exists(expected_pdf):
            os.rename(expected_pdf, pdf_output_path)
            print(f"[Success] 從 Word 產出的 PDF 報告已產出至: {pdf_output_path}")
    except Exception as e:
        print(f"[Warning] Word 轉 PDF 失敗，可能需要安裝 LibreOffice: {e}")

if __name__ == "__main__":
    import datetime
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    skill_root = os.path.dirname(script_dir)
    # Resolve workspace root: workspace/skills/iEMS_product_offering/scripts -> workspace/
    workspace_root = os.path.dirname(os.path.dirname(skill_root))
    
    # 支援外部帶入輸入/輸出路徑，若無則依時間戳建立
    if len(sys.argv) > 2:
        input_md = sys.argv[1]
        output_docx = sys.argv[2]
    else:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        # Output to workspace/reports/ (persisted and accessible by OpenClaw gateway)
        target_dir = os.path.join(workspace_root, "reports", timestamp)
        os.makedirs(target_dir, exist_ok=True)
        
        input_md = os.path.join(workspace_root, "reports", "report.md")
        output_docx = os.path.join(target_dir, f"AWS_Solution_Proposal_{timestamp}.docx")
    
    create_report_word(input_md, output_docx)

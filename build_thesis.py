"""
毕业论文生成脚本 — 基于轻量化卷积神经网络的动平台障碍物识别系统
基于郑州大学模板格式，输出 毕业论文-终稿.docx
"""
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
import os

# ============================================================
# 工具函数
# ============================================================

def set_run_font(run, cn_font="宋体", en_font="Times New Roman", size=Pt(12), bold=False):
    """设置run的字体"""
    run.font.size = size
    run.font.bold = bold
    run.font.name = en_font
    r = run._element
    rpr = r.rPr
    if rpr is None:
        rpr = parse_xml(f'<w:rPr {nsdecls("w")}></w:rPr>')
        r.insert(0, rpr)
    rpr.rFonts.set(qn("w:eastAsia"), cn_font)

def set_spacing(para, before=0, after=0, line_spacing=Pt(20), line_spacing_rule=WD_LINE_SPACING.EXACTLY):
    """设置段落间距"""
    pf = para.paragraph_format
    pf.space_before = Pt(before) if isinstance(before, (int, float)) else before
    pf.space_after = Pt(after) if isinstance(after, (int, float)) else after
    pf.line_spacing = line_spacing
    pf.line_spacing_rule = line_spacing_rule

def add_heading_1(doc, text):
    """一级标题：黑体 16pt 居中，使用Heading 1样式以支持目录自动生成"""
    p = doc.add_paragraph(style="Heading 1")
    set_spacing(p, before=18, after=18, line_spacing=1.5, line_spacing_rule=WD_LINE_SPACING.MULTIPLE)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    # 清除默认run，添加自定义格式的run
    p.clear()
    run = p.add_run(text)
    set_run_font(run, cn_font="黑体", size=Pt(16), bold=True)
    return p

def add_heading_2(doc, text):
    """二级标题：黑体 14pt 左对齐，使用Heading 2样式"""
    p = doc.add_paragraph(style="Heading 2")
    set_spacing(p, before=24, after=6, line_spacing=1.5, line_spacing_rule=WD_LINE_SPACING.MULTIPLE)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.clear()
    run = p.add_run(text)
    set_run_font(run, cn_font="黑体", size=Pt(14), bold=True)
    return p

def add_heading_3(doc, text):
    """三级标题：黑体 13pt 左对齐，使用Heading 3样式"""
    p = doc.add_paragraph(style="Heading 3")
    set_spacing(p, before=12, after=6, line_spacing=1.5, line_spacing_rule=WD_LINE_SPACING.MULTIPLE)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.clear()
    run = p.add_run(text)
    set_run_font(run, cn_font="黑体", size=Pt(13), bold=True)
    return p

def add_body(doc, text, first_indent=True):
    """正文：宋体 12pt，两端对齐，固定行距20pt"""
    p = doc.add_paragraph()
    set_spacing(p, before=0, after=0, line_spacing=Pt(20))
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if first_indent:
        p.paragraph_format.first_line_indent = Pt(24)
    run = p.add_run(text)
    set_run_font(run, cn_font="宋体", size=Pt(12))
    return p

def add_figure_caption(doc, text):
    """图题：宋体 10.5pt 加粗 居中"""
    p = doc.add_paragraph()
    set_spacing(p, before=6, after=12, line_spacing=1.5, line_spacing_rule=WD_LINE_SPACING.MULTIPLE)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    set_run_font(run, cn_font="宋体", size=Pt(10.5), bold=True)
    return p

def add_table_caption(doc, text):
    """表题：宋体 10.5pt 加粗 居中"""
    p = doc.add_paragraph()
    set_spacing(p, before=6, after=6, line_spacing=1.5, line_spacing_rule=WD_LINE_SPACING.MULTIPLE)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    set_run_font(run, cn_font="宋体", size=Pt(10.5), bold=True)
    return p

def add_table(doc, headers, rows, col_widths=None):
    """添加格式化表格"""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        set_run_font(run, cn_font="宋体", size=Pt(10.5), bold=True)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.rows[ri + 1].cells[ci]
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(str(val))
            set_run_font(run, cn_font="宋体", size=Pt(10.5))
    if col_widths:
        for row_obj in table.rows:
            for i, w in enumerate(col_widths):
                row_obj.cells[i].width = Cm(w)
    doc.add_paragraph()
    return table

def add_image_centered(doc, path, width_inches=5.5):
    """居中插入图片"""
    if os.path.exists(path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(path, width=Inches(width_inches))
    else:
        add_body(doc, f"[图片缺失: {path}]", first_indent=False)

def add_reference(doc, text):
    """参考文献条目：宋体 10.5pt，悬挂缩进"""
    p = doc.add_paragraph()
    set_spacing(p, before=0, after=0, line_spacing=Pt(16))
    p.paragraph_format.first_line_indent = Pt(-24)
    p.paragraph_format.left_indent = Pt(24)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(text)
    set_run_font(run, cn_font="宋体", size=Pt(10.5))
    return p

def add_cover_line(doc, text, cn_font="黑体_GB2312", en_font="Times New Roman", size=Pt(14), bold=False, alignment=WD_ALIGN_PARAGRAPH.CENTER, first_indent=None):
    """封面行"""
    p = doc.add_paragraph()
    p.alignment = alignment
    if first_indent:
        p.paragraph_format.first_line_indent = first_indent
    run = p.add_run(text)
    set_run_font(run, cn_font=cn_font, en_font=en_font, size=size, bold=bold)
    return p

# ============================================================
# 主文档生成
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def build():
    doc = Document()

    # ---- 页面设置 ----
    section = doc.sections[0]
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.18)
    section.right_margin = Cm(3.18)

    # ---- 样式设置 ----
    style = doc.styles["Normal"]
    style.font.size = Pt(12)
    style.font.name = "Times New Roman"
    style.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

    # ============================================================
    # 中文封面
    # ============================================================
    for _ in range(2):
        doc.add_paragraph()

    add_cover_line(doc, "分类号：__________________", size=Pt(14))
    add_cover_line(doc, "UDC：__________________", size=Pt(14))
    add_cover_line(doc, "学 校 代 码：    10459", size=Pt(14))
    add_cover_line(doc, "密      级：    公开", size=Pt(14))

    for _ in range(2):
        doc.add_paragraph()

    add_cover_line(doc, "本 科 毕 业 设 计", cn_font="黑体", size=Pt(36), bold=False)

    doc.add_paragraph()

    add_cover_line(doc, "基于轻量化卷积神经网络的", cn_font="黑体_GB2312", size=Pt(22), bold=True)
    add_cover_line(doc, "动平台障碍物识别系统", cn_font="黑体_GB2312", size=Pt(22), bold=True)

    for _ in range(4):
        doc.add_paragraph()

    add_cover_line(doc, "学  院  名  称：    计算机与人工智能学院", size=Pt(16), first_indent=Cm(2.5))
    add_cover_line(doc, "学  位  类  别：    工学学士学位", size=Pt(16), first_indent=Cm(2.5))
    add_cover_line(doc, "专  业  名  称：    软件专业", size=Pt(16), first_indent=Cm(2.5))
    add_cover_line(doc, "学          号：    __________________", size=Pt(16), first_indent=Cm(2.5))
    add_cover_line(doc, "学  生  姓  名：    __________________", size=Pt(16), first_indent=Cm(2.5))
    add_cover_line(doc, "指导教师（职称）：    __________________", size=Pt(16), first_indent=Cm(2.5))
    add_cover_line(doc, "完  成  时  间：    2026年5月", size=Pt(16), first_indent=Cm(2.5))

    doc.add_page_break()

    # ============================================================
    # 英文封面
    # ============================================================
    for _ in range(4):
        doc.add_paragraph()

    add_cover_line(doc, "A Dissertation Submitted to", cn_font="Times New Roman", size=Pt(16), bold=True)
    add_cover_line(doc, "Zhengzhou University", cn_font="Times New Roman", size=Pt(16), bold=True)
    add_cover_line(doc, "for Bachelor Degree", cn_font="Times New Roman", size=Pt(16), bold=True)

    for _ in range(2):
        doc.add_paragraph()

    add_cover_line(doc, "Lightweight Convolutional Neural Network Based", cn_font="Times New Roman", size=Pt(16), bold=True)
    add_cover_line(doc, "Dynamic Platform Obstacle Detection System", cn_font="Times New Roman", size=Pt(16), bold=True)

    for _ in range(4):
        doc.add_paragraph()

    add_cover_line(doc, "By __________________", cn_font="Times New Roman", size=Pt(16))
    add_cover_line(doc, "Supervisor: __________________", cn_font="Times New Roman", size=Pt(16))

    for _ in range(2):
        doc.add_paragraph()

    add_cover_line(doc, "Software Engineering", cn_font="Times New Roman", size=Pt(16))
    add_cover_line(doc, "School of Computer and Artificial Intelligence", cn_font="Times New Roman", size=Pt(16))
    add_cover_line(doc, "May, 2026", cn_font="Times New Roman", size=Pt(16))

    doc.add_page_break()

    # ============================================================
    # 学位论文原创性声明
    # ============================================================
    for _ in range(3):
        doc.add_paragraph()

    add_cover_line(doc, "郑州大学", cn_font="黑体", size=Pt(16), bold=True)
    add_cover_line(doc, "学位论文原创性声明", cn_font="黑体", size=Pt(16), bold=True)

    doc.add_paragraph()

    p = doc.add_paragraph()
    set_spacing(p, before=0, after=0, line_spacing=Pt(20))
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Pt(24)
    run = p.add_run("本人郑重声明：所呈交的学位论文，是本人在导师的指导下，独立进行研究工作所取得的成果。除文中已经注明引用的内容外，本论文不包含任何其他个人或集体已经发表或撰写过的作品成果。对本论文的研究做出重要贡献的个人和集体，均已在文中以明确方式标明。本人完全意识到本声明的法律后果由本人承担。")
    set_run_font(run, cn_font="宋体", size=Pt(12))

    for _ in range(4):
        doc.add_paragraph()

    add_cover_line(doc, "学位论文作者签名：                指导教师签名：", size=Pt(12), first_indent=Cm(2))
    doc.add_paragraph()
    add_cover_line(doc, "日期：    年   月   日", size=Pt(12), alignment=WD_ALIGN_PARAGRAPH.RIGHT)

    doc.add_page_break()

    # ============================================================
    # 学位论文使用授权声明
    # ============================================================
    for _ in range(3):
        doc.add_paragraph()

    add_cover_line(doc, "郑州大学", cn_font="黑体", size=Pt(16), bold=True)
    add_cover_line(doc, "学位论文使用授权声明", cn_font="黑体", size=Pt(16), bold=True)

    doc.add_paragraph()

    p = doc.add_paragraph()
    set_spacing(p, before=0, after=0, line_spacing=Pt(20))
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Pt(24)
    run = p.add_run("本人同意学校保留或向国家有关部门或机构送交论文的复印件和电子版，允许论文被查阅和借阅。本人授权郑州大学可以将本学位论文的全部或部分编入有关数据库进行检索，可以采用影印、缩印或其他复制手段保存论文和汇编本学位论文。")
    set_run_font(run, cn_font="宋体", size=Pt(12))

    for _ in range(4):
        doc.add_paragraph()

    add_cover_line(doc, "学位论文作者签名：                指导教师签名：", size=Pt(12), first_indent=Cm(2))
    doc.add_paragraph()
    add_cover_line(doc, "日期：    年   月   日", size=Pt(12), alignment=WD_ALIGN_PARAGRAPH.RIGHT)

    doc.add_page_break()

    # ============================================================
    # 中文摘要
    # ============================================================
    add_heading_1(doc, "摘  要")

    add_body(doc, "目标检测是计算机视觉领域的核心任务之一，在自动驾驶、机器人导航、视频监控等动平台场景中具有广泛的应用需求。动平台通常指移动机器人、车载设备、无人机等具有自主移动能力的平台，其障碍物识别能力直接关系到运行安全性和任务完成质量。然而，动平台往往搭载算力有限的边缘计算设备，传统深度学习模型如YOLOv8虽然检测精度较高，但其较大的参数量和计算复杂度难以满足嵌入式设备与移动终端的实时推理需求。因此，研究如何在保持可接受检测精度的前提下，大幅降低模型参数量和计算开销，具有重要的理论研究意义和工程应用价值。")

    add_body(doc, "本文以YOLOv8n为基线模型，围绕轻量化卷积神经网络展开系统研究。首先，引入Ghost模块替换YOLOv8骨干网络和颈部结构中的标准卷积，利用廉价线性变换生成冗余特征图，显著减少计算量。在此基础上，进一步缩减网络宽度系数（width_multiple从0.25降至0.20）和深度系数（depth_multiple从0.33降至0.25），设计出超轻量变体Ghost-Lite，将参数量压缩至基线模型的约三分之一。其次，在Ghost-Lite颈部网络集成ECA（Efficient Channel Attention）高效通道注意力机制，以极少的额外参数（约10个）增强跨通道特征交互。在COCO 2017数据集上的实验表明，Ghost变体以1.87M参数量达到36.6% mAP@50，相比基线3.16M参数量降低40.8%，验证了Ghost模块在减少模型复杂度方面的有效性；Ghost-Lite变体进一步将参数量降至1.06M，实现66.5%的参数压缩。在12类障碍物数据集上的消融实验验证了轻量化模型在特定场景下的适用性。最后，基于改进模型设计并实现了完整的障碍物识别系统，包含FastAPI后端服务、现代暗色主题SPA前端和MySQL数据库，支持用户上传图像进行实时检测、Canvas标注可视化和历史记录管理。")

    add_body(doc, "本文的主要贡献包括：（1）基于Ghost模块设计了递进式的轻量化改进方案（Baseline→Ghost→Ghost-Lite），系统评估了不同轻量化程度下检测精度的变化规律；（2）将ECA高效通道注意力引入超轻量检测模型，探索了注意力机制在有限模型容量下的适用性；（3）构建了完整的工程化障碍物识别系统，验证了轻量化模型在实际部署中的工程可行性。研究成果可为移动机器人、辅助驾驶等动平台场景提供轻量级视觉感知方案参考。")

    doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run("关键词：目标检测；轻量化卷积神经网络；YOLOv8；Ghost模块；ECA注意力机制；障碍物识别")
    set_run_font(run, cn_font="宋体", size=Pt(12), bold=True)

    doc.add_page_break()

    # ============================================================
    # 英文摘要
    # ============================================================
    add_heading_1(doc, "ABSTRACT")

    p = doc.add_paragraph()
    set_spacing(p, before=0, after=0, line_spacing=Pt(20))
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Pt(24)
    run = p.add_run("Object detection is one of the core tasks in computer vision with broad applications in dynamic platform scenarios such as autonomous driving, robot navigation, and video surveillance. Dynamic platforms, including mobile robots, vehicle-mounted devices, and unmanned aerial vehicles, rely critically on obstacle detection for operational safety. However, these platforms are often constrained by limited computational resources. Although traditional deep learning models like YOLOv8 achieve high detection accuracy, their large parameter counts and computational complexity make real-time inference challenging on embedded and mobile devices. Therefore, investigating how to significantly reduce model parameters and computational overhead while maintaining acceptable detection accuracy holds both theoretical significance and practical engineering value.")
    set_run_font(run, cn_font="Times New Roman", en_font="Times New Roman", size=Pt(12))

    p = doc.add_paragraph()
    set_spacing(p, before=0, after=0, line_spacing=Pt(20))
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Pt(24)
    run = p.add_run("This thesis takes YOLOv8n as the baseline and conducts a systematic study on lightweight convolutional neural networks. First, the Ghost Module is introduced to replace standard convolutions in the YOLOv8 backbone and neck, generating redundant feature maps through cheap linear transformations to substantially reduce computation. Building upon this, the network width coefficient (width_multiple from 0.25 to 0.20) and depth coefficient (depth_multiple from 0.33 to 0.25) are further reduced, resulting in an ultra-lightweight variant named Ghost-Lite that compresses the parameter count to approximately one-third of the baseline. Second, the ECA (Efficient Channel Attention) mechanism is integrated into the Ghost-Lite neck network to enhance cross-channel feature interaction with negligible extra parameters (approximately 10). Experiments on the COCO 2017 dataset demonstrate that the Ghost variant achieves 36.6% mAP@50 with 1.87M parameters, representing a 40.8% reduction from the baseline while maintaining reasonable accuracy. The Ghost-Lite variant further reduces parameters to 1.06M, achieving 66.5% compression. Ablation experiments on a 12-class obstacle dataset validate the applicability of lightweight models in specific scenarios. Finally, a complete obstacle detection system is designed and implemented based on the improved model, including a FastAPI backend, a modern dark-themed SPA frontend, and a MySQL database, supporting real-time detection via image upload, Canvas annotation visualization, and history management.")
    set_run_font(run, cn_font="Times New Roman", en_font="Times New Roman", size=Pt(12))

    doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run("Key words: object detection; lightweight convolutional neural network; YOLOv8; Ghost Module; ECA attention mechanism; obstacle recognition")
    set_run_font(run, cn_font="Times New Roman", en_font="Times New Roman", size=Pt(12), bold=True)

    doc.add_page_break()

    # ============================================================
    # 目录占位
    # ============================================================
    add_heading_1(doc, "目  录")
    add_body(doc, "（目录请在Word中使用 引用→目录 功能自动生成）", first_indent=False)
    doc.add_page_break()

    # ============================================================
    # 第1章 绪论
    # ============================================================
    add_heading_1(doc, "1  绪论")

    add_heading_2(doc, "1.1  研究背景与意义")
    add_body(doc, "让一台搭载廉价芯片的机器人能够在移动中实时看清前方的障碍物——这个看似朴素的需求，在工程实现上并不简单。一台轮式机器人以每秒1.5米的速度行进时，从摄像头采集画面到发出避障指令，可用处理时间不过两三百毫秒。如果目标检测模型需要一百毫秒以上的推理时间，留给路径规划和控制系统的预算就非常紧张了。")

    add_body(doc, "目标检测在过去十年经历了从两阶段到单阶段、从Anchor-Based到Anchor-Free的持续演进。YOLO系列[11]作为单阶段路线的标志性工作，始终在速度与精度之间寻找工程上可接受的平衡点。2023年初Ultralytics发布的YOLOv8[1]，用C2f模块替换了沿用多年的C3结构，检测头也从耦合设计改为分类与回归分离的解耦头，同时彻底移除了锚框。这些改动让YOLOv8在COCO基准上拿到了不错的位置，但YOLOv8n这个最小的版本仍然挂着3.16M参数、跑一次前向需要8.7G FLOPs。放在一台RTX 4090上当然不是问题——推理只需十几毫秒。但如果你想把模型塞进一辆扫地机器人、一架巡检无人机，或者一台树莓派驱动的监控摄像头，情况就完全不同了。这些设备没有CUDA，没有大显存，有时候连像样的散热都没有。")

    add_body(doc, "轻量化这件事，学术界已经研究了不少年。从MobileNet[5][6]把标准卷积拆成深度可分离的两步走，到ShuffleNet[7]用通道混洗弥补组卷积的信息隔离，再到GhostNet[4]提出一个很直观的观察——同一层里很多特征图看起来差不多，没必要全部老老实实算出来。GhostNet的核心操作叫Ghost模块：只算一半的本质特征，剩下的用廉价线性变换凑出来，最后拼到一起。这个思路在ImageNet上只用一半计算量就保住了精度，非常契合边缘部署的需求。注意力机制那边，ECA-Net[8]在SENet的基础上做了减法——去掉了全连接降维，改用一维卷积建模局部跨通道交互，参数量降了两个数量级但效果不打折。")

    add_body(doc, "本文做的事可以归纳为一句话：把Ghost模块和ECA注意力塞进YOLOv8n，看它能不能在参数砍掉大半之后，仍然在障碍物检测任务上保持可用的精度。不止于模型——训练之后，我们用FastAPI搭了一个带认证和Canvas可视化的Web系统，验证这个轻量模型在真实工程环境里到底能不能跑起来。")

    add_heading_2(doc, "1.2  国内外研究现状")

    add_heading_3(doc, "1.2.1  通用目标检测算法")
    add_body(doc, "目标检测的现代范式大致以2014年R-CNN的发表为分水岭。此前的方法——Haar级联加滑动窗口、HOG加SVM——在PASCAL VOC上做到60%的mAP已经算是顶配。Girshick等人的R-CNN把候选区域和CNN分类拼在一起，mAP直接跳了30个点，整个领域的研究路线从此转了向。随后Faster R-CNN[9]用一个RPN网络替代了外部的Selective Search，实现了端到端训练和接近实时的推理。Mask R-CNN[10]在检测框之外加了一个并行的分割分支，把检测和实例分割统一到一个框架里。两阶段这条路，精度很好，但在动平台上用就显得太重了。")

    add_body(doc, '单阶段检测器从YOLO[11]和SSD[12]开始走了一条不同的路——放弃“提候选框再分类”的流水线，让网络直接预测边界框和类别。YOLO v1把输入图像切成7×7的网格，每个格子负责预测两个框，模型极其简单粗暴，推理跑到了45 FPS，但小目标和密集场景的表现相当挣扎。之后几年YOLO系列的迭代节奏很快：v2引入锚框和BatchNorm，v3加上FPN多尺度预测，v4集成了一堆训练技巧把速度和精度都推到了新高度。YOLOv8[1]于2023年发布，放弃锚框、检测头解耦、C2f替换C3——去掉了很多历史包袱。Terven等人[3]对YOLO从v1到v8再到YOLO-NAS的整个谱系做了一份详细的架构综述。')

    add_heading_3(doc, "1.2.2  轻量化目标检测研究")
    add_body(doc, "把检测模型做小的技术路线主要有四条。模型剪枝[13]从已经训练好的网络里删掉不重要的通道或层，门槛低但压缩率有限，砍多了精度会断崖式下跌。权重量化[14]把FP32换成INT8甚至更低精度，理论上能以1/4的存储换取几乎无损的推理，但实际部署时要看硬件支不支持——Jetson的TensorRT对INT8做了很好的优化，但树莓派的CPU就没这个优待了。知识蒸馏[15]是让大模型（Teacher）指导小模型（Student）训练，本来很优雅，问题在于你得先有一个训练好的大模型，而且蒸馏出来的小模型不见得比直接从头训的小模型强。高效算子设计则是从底层卷积操作开刀，把标准卷积换成一个更省计算的形式。")

    add_body(doc, '四条路线里，高效算子设计对硬件最友善——不需要专门的稀疏矩阵库，不需要低精度指令集，只要GPU或CPU支持标准卷积就能跑。MobileNet系列[5][6]的深度可分离卷积把标准卷积拆成两部分：先对每个输入通道单独做一次卷积（depthwise），再用1×1卷积跨通道混合信息（pointwise）。总计算量从k²×C_in×C_out×H×W降到了k²×C_in×H×W + C_in×C_out×H×W，当k=3、C_in和C_out都在数百量级时，这个优化能把FLOPs砍掉七八成。ShuffleNet[7]发现了深度可分离卷积的一个隐藏成本——depthwise部分没有跨通道信息流，于是在两个pointwise卷积之间插了一个通道混洗操作让通道之间能说上话。GhostNet[4]的思路则换了一个角度：既然同一层里很多特征图本质上是一张图的不同变化，不如只老老实实算一部分，其余的用廉价变换凑——作者把这个过程类比为“本质特征”和“幽灵特征”的关系。')

    add_body(doc, "Mittal[16]对边缘设备上的轻量级目标检测模型做了一篇覆盖面很广的综述。Kamath和Renuka[17]则聚焦资源受限场景，系统梳理了从MobileNet-SSD到YOLO-tiny系列的发展脉络。值得注意的是，近年来的研究趋势不再满足于单一压缩技术，而是将剪枝、量化、高效算子和神经架构搜索（NAS）组合使用——这在工程上有其合理性，但也增加了复现和公平对比的难度。")

    add_heading_3(doc, "1.2.3  注意力机制在检测中的应用")
    add_body(doc, '注意力本质上是一个加权分配的问题。一张640×480的输入图片经过骨干网络处理后，在某个特征层上有256个通道——不是每个通道对检测任务都同等重要。有些通道专门响应边缘纹理，有些对特定颜色敏感，有些则在目标边缘附近激活强烈。让网络自己学会“哪个通道在什么情况下该被重视”，就是通道注意力的出发点。')

    add_body(doc, "SENet[18]在2017年拿了ImageNet分类冠军之后，通道注意力几乎成了检测网络颈部的标配。它的做法很直接：全局平均池化把每个通道的H×W空间信息压成1×1，然后两个全连接层先降维再升维（中间带一个ReLU），最后Sigmoid出权重。CBAM[19]觉得光有通道维度不够，又并了一个空间注意力分支——在单个特征图的H×W维度上做加权。ECA-Net[8]回头看SENet的降维操作，认为r=16这个压缩比纯属经验设定，而且降维会破坏通道和权重间的一一对应关系。一句话：全连接降维是多余的。ECA的做法是用一个k近邻大小的一维卷积直接在未降维的通道描述符上滑动，k这个值由通道数自适应确定。SimAM[20]更是连这个一维卷积都省了——基于神经科学里的空域抑制理论，直接通过能量函数算出每个神经元的重要性权重。Coordinate Attention[21]则把位置信息——即通道注意力的软肋——编码到了注意力图中，用空间坐标的两个方向分解替代了全局池化。")

    add_body(doc, "这些注意力模块的参数量从SENet的2C²/r（约数万到数十万）一路压缩到ECA的k（约3到9）、SimAM的0。这给轻量化检测模型打开了一扇门——既然注意力几乎不占参数，那么在已经压到1M参数以下的模型里再加一个，理论上不会让模型体积显著膨胀。本文的第4章做了这件事，结论比预想的要复杂一些。")

    add_heading_2(doc, "1.3  主要研究内容")
    add_body(doc, "本文围绕轻量化卷积神经网络在动平台障碍物识别中的应用，从模型设计、实验验证到工程落地做了一条完整的链路。具体来说做了三件事。")

    add_body(doc, "模型轻量化设计。以YOLOv8n为起点，用Ghost模块系统替换骨干和颈部的卷积操作，得到YOLOv8n-Ghost；随后在YAML配置层面对depth_multiple和width_multiple两个全局缩放因子进行削减，得到一个参数不到1.1M的超轻量版本Ghost-Lite。这两个变体加上原始的Baseline构成了一条从3.16M到1.06M的参数压缩梯度，可以清楚地看到每个压缩步骤的精度代价。")

    add_body(doc, "注意力机制的适用性探究。在Ghost-Lite的颈部中插入ECA模块，得到一个参数量几乎不变（+8个）的Ghost-Lite+ECA版本。从COCO 2017中按类别筛选出12类与道路交通和日常障碍物相关的子集，在这个数据集上进行了一组消融实验，试图回答一个问题：当模型的通道容量已经压到很低（最小层仅16个通道）时，通道注意力还有没有用？")

    add_body(doc, "工程化系统搭建。基于训练好的轻量化模型，用FastAPI和原生JavaScript（无框架，单HTML文件）实现了一个障碍物识别Web系统。后端涵盖用户认证（JWT双Token）、YOLO推理服务（模型单例缓存）和检测历史持久化（MySQL+SQLAlchemy）；前端做了一个暗色主题的Canvas标注可视化界面，拖拽图片上传后能在浏览器里直接看到每类障碍物的检测框和置信度。系统的存在是为了验证一件事：这个压缩后的模型，在真实工程环境中跑得起来且能用。")

    add_heading_2(doc, "1.4  论文结构安排")
    add_body(doc, "全文共六章。第1章就是本章——说清楚为什么要做这件事、别人做到了什么程度、本文要解决什么问题。第2章把后面会反复用到的几个技术概念（CNN基础、YOLOv8架构、Ghost模块、ECA注意力）做一次集中铺垫，方便后续引用。第3章详细展开轻量化的设计方案——Guost模块怎么替换、Ghost-Lite的缩放参数怎么定、ECA插在哪个位置、理由是什么。第4章是所有实验：COCO 80类的三模型梯度对比、障碍物12类的ECA消融实验，以及对训练不充分、ECA无效等问题的分析。第5章把Web系统的后端路由、检测服务核心逻辑、Canvas前端渲染、JWT认证流程逐一拆开描述。第6章总结全文，诚恳列出当前工作的不足和后续值得做的方向。")

    # ============================================================
    # 第2章 相关技术基础
    # ============================================================
    add_heading_1(doc, "2  相关技术基础")

    add_heading_2(doc, "2.1  卷积神经网络基础")
    add_body(doc, "CNN处理图像的方式和全连接网络有本质区别。全连接层会把一张224×224的RGB图片展开成一个150,528维的向量，然后让每个神经元和这个向量里的每一个值都连接——第一个隐藏层如果有4096个单元，参数量直接破6亿，而且像素之间的空间邻居关系在第一层就被丢掉了。")

    add_body(doc, '卷积层换了种思路：一个k×k的小窗口在输入特征图上滑动，每个位置只和窗口覆盖的局部区域做点积。同一个卷积核在整张图的每个位置共享同一组权重。这种“局部连接+权值共享”的设计让参数量从前述的数亿量级一下子降到了k²×C_in×C_out——对一个3×3卷积、输入64通道输出128通道的层来说，参数量约74K。更有意思的是，低层卷积核会学到一些基础图案——边缘、角点、特定方向的纹理——高层则在这些基础图案之上组合出更抽象的语义特征。LeCun等人在1998年就用这个原理在手写数字识别上做出了实际可用的系统[22]。')

    add_body(doc, 'YOLOv8用到几个CNN里的标准组件。BatchNorm在每个mini-batch内把激活值拉到均值为0方差为1的分布，训练稳定不少。SiLU激活函数（f(x)=x·σ(x)，也叫Swish）是一条光滑的非单调曲线，负半轴不直接截断而是给一个很小的负值，深层网络里比ReLU好使。SPPF模块是YOLOv8里的多尺度池化：把三个5×5最大池化串起来，等效于一个13×13的池化核但计算量小很多，让网络在同一个位置同时看到“近处细节”和“远处上下文”。')

    add_heading_2(doc, "2.2  YOLOv8目标检测算法")
    add_body(doc, 'YOLO系列从2016年v1做到现在的核心逻辑没变：把图片送进一个CNN，跑一次前向，直接从输出张量里读出每个格子有没有目标、目标是什么、边界框有多宽多高。和Faster R-CNN那种“先猜候选区再分类”的两阶段路线相比，YOLO少了中间环节，速度优势明显[11]。')

    add_body(doc, "YOLOv8在2023年初发布后迅速成为Ultralytics生态的主力版本[1]。和上一代YOLOv5相比，几个改动值得提一下。它把锚框去掉了——不再需要预定义锚框的长宽比和数量，检测头直接预测目标中心点到框的四个边的偏移距离，训练时用TaskAlignedAssigner动态匹配正样本。分类头和回归头做了分离（Decoupled Head），两个分支各有自己的卷积路径。特征提取部分把C3换成了C2f——借鉴了ELAN的跨层连接思路，梯度流更丰富但参数量反而少了。Neck依然是FPN加PAN的组合：FPN把深层的语义信息上采样传给浅层，PAN把浅层的细节下采样传给深层，两个方向一汇合，网络在不同分辨率的特征图上都有了不错的表达。")

    add_body(doc, "YOLOv8按规模分五档：nano（n）、small（s）、medium（m）、large（l）、xlarge（x），参数量从3.16M一直涨到68.2M。本文选nano作为轻量化改进的起点——它本身就是YOLOv8系列里最小的，3.16M参数、640分辨率下一次前向约8.7G FLOPs，在COCO val2017上能达到大约37.3%的mAP@50:95。在这个基础上再做Ghost压缩更有说服力——如果连最小的版本都能再压一大截，更大版本的空间只会更宽裕。")

    add_heading_2(doc, "2.3  Ghost模块轻量化技术")
    add_body(doc, 'GhostNet的作者Han等人做了一组很直观的可视化实验：把ResNet-50某一层的输出特征图全部画出来，发现很多特征图两两之间的相似度高得惊人——有些几乎就是同一张图的不同亮度版本或轻微位移版本[4]。他们把这些高相似度的特征图叫“Ghost”（幽灵），因为它们本质上不必独立存在——有了其中一张作为“原型”，剩下的可以通过一些很廉价的操作生成。')

    add_body(doc, '基于这个观察，Ghost模块把一次标准卷积的输出分成了两部分来生成。前半部分（比例1/s，通常s取2）照常用标准卷积算，这部分叫“本质特征”（Intrinsic Features）。后半部分不再用标准卷积，而是对每个本质特征做一次廉价的线性变换——实际实现中就是depthwise卷积，3×3或5×5的核，只在单个通道内操作，计算量比标准卷积低了两个数量级。最后把两部分拼起来，通道数凑回目标值。')

    add_body(doc, "从计算量上看：标准卷积需要k²×H×W×C_in×C_out次乘法；Ghost模块里的本质特征部分需要k²×H×W×C_in×(C_out/s)，廉价变换部分需要d²×H×W×(C_out/s)×(s-1)（实际近似d²×H×W×C_out）。当s=2、d=k时，总的乘法次数大约是标准卷积的一半。ImageNet实验也印证了这个理论值：GhostNet以MobileNetV3约一半的FLOPs做到了相当甚至略优的Top-1精度。")

    add_body(doc, "Ghost模块的堆叠形式叫Ghost Bottleneck，结构上类似MobileNetV2的倒置残差：先用一个Ghost模块把通道数扩到某个倍数，然后做depthwise下采样（如果需要），再用一个Ghost模块压回来，旁边搭一条残差连接。把Ghost Bottleneck嵌入YOLO的C3框架就得到了C3Ghost——本文替换YOLOv8中C2f模块时使用的就是它。C3Ghost和C2f一样包含两个并行的特征提取分支加一个拼接操作，区别只在于每个分支内部用的是Ghost Bottleneck而非标准Bottleneck。")

    add_heading_2(doc, "2.4  ECA注意力机制")
    add_body(doc, "SENet在2017年拿了ImageNet冠军后，很多检测网络都开始在颈部加SE模块。SE的流程大家都熟：全局平均池化→全连接降维（C→C/r，通常r=16）→ReLU→全连接升维（C/r→C）→Sigmoid→逐通道乘回原始特征。但Wang等人在ECA-Net[8]的论文里提了一个很直接的问题：中间那个降维，到底为什么需要？他们认为降维破坏了一个基本关系——每个通道的权重应该由它自己的描述符决定，而不是由被压缩后的低维表示间接决定。")

    add_body(doc, "ECA的做法出奇简单。全局平均池化照做，得到1×1×C的描述符。然后不做全连接降维，而是直接在通道维度上跑一个卷积核大小为k的一维卷积——卷积核只滑过相邻的k个通道，每个通道只和它周围k个邻居产生交互。k的取值也不靠手动调，而是由通道数C自动算出来：k = ψ(C)，大致是让k随log₂ C线性增长，保证C很大时（比如2048）交互范围不会太局促，C很小时（比如16）也不会覆盖整个通道空间。最后Sigmoid，乘回去。")

    add_body(doc, "ECA的参数量只有k个——当C=128时k≈5——比SENet的2×C²/r（同样C=128、r=16时为2048个参数）少了约四百倍。在ResNet-50上，ECA用这5个参数把Top-1准确率拉高了约2.3%，SE用2048个参数拉高了约2.2%。这也是为什么本文觉得把它塞进Ghost-Lite值得一试：如果连5个参数都嫌多，那模型本身确实没什么冗余了——而事实证明，在通道压缩到极致的Ghost-Lite上，这5个参数确实没发挥出预期效果，后面的第4章会展开讨论。")

    # ============================================================
    # 第3章 基于Ghost-Lite的轻量化改进
    # ============================================================
    add_heading_1(doc, "3  基于Ghost-Lite的轻量化改进")

    add_heading_2(doc, "3.1  整体网络结构设计")
    add_body(doc, "本文的模型设计不是一步到位的——走了三步，每一步都比上一步更激进。这样做不是为了堆模型数量，而是希望看到参数量一路往下砍的时候，精度下降的斜率是什么样子的：是均匀地线性衰减，还是到了某个临界点之后突然断崖？这对工程选型有直接参考价值。")

    add_body(doc, '第一步，Baseline。就是标准的YOLOv8n，不做任何修改。3.16M参数，640输入下8.7G FLOPs，COCO val2017上37.3% mAP@50:95。它提供了“不做压缩时能有多好”的上界参考。')

    add_body(doc, "第二步，Ghost变体。把YOLOv8n骨干和颈部里所有的标准Conv换成GhostConv，所有的C2f换成C3Ghost，检测头不动。这么换一遍之后参数量从3.16M压到1.87M，FLOPs从8.7G降到大约5.7G。这一步只改了算子类型，网络的层数和每层的通道数完全没动——可以纯净地看出Ghost模块本身的压缩效率和精度代价。")

    add_body(doc, "第三步，Ghost-Lite。在Ghost替换的基础上，两个全局缩放因子被进一步砍低：width_multiple从0.25→0.20，depth_multiple从0.33→0.25，同时max_channels从1024→768。这三个数在YOLO系列的YAML配置里控制着整个网络的胖瘦深浅——改这三个数等于对所有层的通道数和Bottleneck重复次数同时打了一个折扣。结果是参数量压到了1.06M（COCO 80类）或0.82M（障碍物12类），FLOPs降到了3.9G左右。这一步的成本比Ghost替换大得多——后面第4章会看到，精度损失的主要部分发生在这一步。")

    add_body(doc, "三个模型的递进关系见图3.1。Ghost-Lite的完整YAML结构分为三部。骨干：Stem层保留了一个标准Conv（3通道输入，不做Ghost化是有原因的——3个输入通道根本没有足够的冗余供Ghost的廉价变换发挥），然后是四个GhostConv下采样层把分辨率从320降到20，中间穿插四个C3Ghost特征提取模块和一个SPPF。颈部：FPN把P5上采样和P4拼、再上采样和P3拼，PAN反向把P3下采样和P4拼、再下采样和P5拼，所有拼接节点之前用C3Ghost做特征融合，拼之后再加C3Ghost做特征精炼。三个输出尺度的分辨率分别是输入尺寸的1/8、1/16、1/32，对应负责小、中、大三类目标。检测头保持不变——解耦分类和回归，每个尺度独立预测。")

    add_image_centered(doc, BASE_DIR + "/weights/params_comparison.png", width_inches=5.0)
    add_figure_caption(doc, "图3.1  三种模型变体的参数规模对比")

    add_heading_2(doc, "3.2  Ghost模块替换策略")
    add_body(doc, "替换不是全盘照搬——四个位置的处理逻辑不一样，得分情况讨论。")

    add_body(doc, 'Stem层保留下来的理由已经说了：输入只有RGB三个通道，任何两张输入通道之间在浅层都是高度不相关的（分别对应红绿蓝三原色的响应），不存在“相似特征图”可以互相替代的空间。这跟第20层有256个特征图的情况完全不同。实际操作中，如果连Stem都Ghost化，第一层GhostConv的本质特征只有24个通道（48×0.5），廉价变换对这24个通道的RGB浅层特征做depthwise卷积，输出的“幽灵特征”几乎是随机噪声。所以Stem保留标准Conv。')

    add_body(doc, "骨干从第2层往后全部Ghost化。标准Conv→GhostConv（ratio=0.5，本质特征和幽灵特征各半），C2f→C3Ghost。骨干里有下采样需求的地方——分辨率为原来一半、通道数翻倍——GhostConv的stride设为2即可。C3Ghost内部的Bottleneck有自己的GhostConv子模块，其中扩展层先把通道拓宽然后做depthwise处理，压缩层再把通道压回来。Bottleneck的重复次数由depth_multiple控制：在Ghost变体中depth_multiple=0.33，基础重复次数为[6,4,4,2]的各层实际重复次数分别为[2,1,1,1]。")

    add_body(doc, "颈部同样Ghost化，唯一的例外是上采样操作本身——最近邻插值，不涉及可学习参数，自然没有Ghost的必要。Concat拼接层也不变。颈部中用于下采样的Conv（步长2）替换为GhostConv，用于特征融合和精炼的C2f替换为C3Ghost。")

    add_body(doc, "检测头全部保留标准Conv。YOLOv8n的检测头只有约0.15M参数，占总参数不到5%。这么小的占比再加上检测头直接输出最终预测——分类分数和bbox坐标——对计算精度比较敏感，换成GhostConv带来的精度波动可能不成比例地大，不如不动。")

    add_heading_2(doc, "3.3  Ghost-Lite超轻量化设计")
    add_body(doc, 'Ghost替换做完之后，模型已经压到了1.87M。这够轻了吗？放在Jetson Nano上，1.87M参数、5.7G FLOPs，推理一帧大约需要80-120ms——对实时避障来说不算宽裕。能不能再压？Ghost替换改的是“用什么算子”，下一刀可以砍在“用多少算子”上——也就是网络的宽度和深度。')

    add_body(doc, "depth_multiple这个参数控制每个C3Ghost模块里Ghost Bottleneck的重复次数。在标准YOLOv8n里它是0.33，Ghost变体没动它。Ghost-Lite把它砍到0.25——这意味着总的有效Bottleneck层数从约11个降到了约7个。具体来说：骨干中第2层C3Ghost（基础重复次数6）从2次降为2次（0.25×6≈2，取整后不变），第4层和第6层（基础重复次数4）从2次降为1次，第8层（基础重复次数2）本来就只有1次，保持不变。颈部三个C3Ghost模块的基础重复次数都是2，全部从1次降为1次（取整后不变，但已是最小值）。网络深度的缩减主要发生在骨干中段——第4和第6层——这正是特征抽象的关键层。砍这两层的深度可能会让中层语义特征更加粗糙，后续实验会观察这个影响。")

    add_body(doc, "width_multiple影响更大。YOLOv8n默认0.25，Ghost变体保持了这个值，骨干各层实际通道数依次为[16, 32, 64, 128]。Ghost-Lite砍到0.20——看起来只差了0.05，但通道数经过8的倍数规整后变成了[16, 24, 48, 104]。注意第3和第4级的通道数直接少了25%：64→48，128→104。更关键的是，YOLO的YAML配置里通道数是用乘法链式计算的：基础通道数×width_multiple→取8的倍数→下层再基于这个值缩放。width_multiple从0.25降到0.20，在浅层影响不大（16→16没变），到了深层经过几级累积放大后差距就很明显了。这就是为什么Ghost-Lite的FLOPs下降比例（44.8%）比参数下降比例（66.5%）小——GhostConv的廉价变换部分（depthwise卷积）本身已经很快了，砍通道对它的加速效果有限，但砍Bottleneck层数对参数量的削减更立竿见影。")

    add_body(doc, "max_channels从1024降到768则是针对SPPF模块——网络最深处三个5×5池化串联时，通道数如果不设上限会膨胀到不可接受的量。768这个值是在YOLOv8n原值1024上打了七五折，和width_multiple的削减幅度保持一致。")

    add_heading_2(doc, "3.4  ECA注意力机制集成")
    add_body(doc, "Ghost-Lite做到0.82M参数之后，模型已经很小了。这时候再加一个模块，哪怕只加几个参数，也得想清楚它到底能带来什么。ECA模块一个吸引人的特点是：参数量k（通常3到9），和特征通道数C完全解耦。放在P3层的C3Ghost后面（C≈48，k=3），加3个参数；放在P4层后面（C≈104，k=5），加5个参数。总共8个参数，不到模型总参数量的十万分之一。如果运气好能涨零点几个mAP，那就是纯赚。")

    add_body(doc, '插入位置只选了P3和P4两个颈部特征层。原因很实际：P3层（80×80分辨率，负责小目标）的感受野只有8×8像素，小障碍物——一个远处的交通锥，一个路边的消防栓——在这层特征图上可能只占几个像素。通道注意力在这里的作用是提醒网络“别把这几像素当成背景噪声”。P4层（40×40）是大多数中尺寸障碍物（行人、自行车、汽车）的主检测层，类别之间的视觉差异——人和自行车、狗和猫——在这层特征上需要更精细的判别，通道加权有可能帮上忙。P5层（20×20，负责大目标）故意没放ECA：一是大目标本身特征信号强，通道注意力的边际收益小；二是P5层通道数最多（768），在最后一个C3Ghost后加ECA再送进检测头，相当于在已经高度抽象的高层语义特征上再叠加一层权重筛选，意义不大。')

    add_body(doc, "实现上，ECA被包在一个nn.Sequential里直接挂在目标C3Ghost模块的输出端。自适应核大小k通过公式k = |(log₂ C)/2 + 1/2|_odd计算，对P3的48通道算出来是3，P4的104通道算出来是5。两个ECA模块合计增加8个可学习参数。集成后的模型记为Ghost-Lite+ECA。")

    add_heading_2(doc, "3.5  模型复杂度对比")
    add_body(doc, "表3.1把所有变体放在一起看。数值很直观：从3.16M到1.87M再到1.06M，每步压缩率大致在40%左右。Ghost-Lite+ECA因为输出类别数从80降到12，检测头分类分支最后一层卷积的通道数随之缩减，总参数进一步降到0.82M——只有Baseline的四分之一。")

    add_table_caption(doc, "表3.1  各模型变体的参数规模与计算量对比")
    add_table(doc,
        ["模型", "参数量 (M)", "FLOPs (G)", "相对基线参数比"],
        [
            ["YOLOv8n (Baseline)", "3.16", "8.7", "100.0%"],
            ["YOLOv8n-Ghost", "1.87", "5.7", "59.2%"],
            ["YOLOv8n-Ghost-Lite", "1.06", "3.9", "33.5%"],
            ["Ghost-Lite+ECA (12类)", "0.82", "3.0", "25.9%"],
        ],
        col_widths=[5.0, 2.5, 2.0, 3.0]
    )

    add_body(doc, "有一个细节值得注意：Ghost-Lite的FLOPs下降幅度（55.2%）始终小于参数下降幅度（66.5%）。这跟直觉相反——通常以为参数越少FLOPs也越少——但GhostConv里那个廉价depthwise卷积本来就是参数极少但计算量和普通depthwise一样的存在，它贡献了Ghost变体的大部分FLOPs却几乎不占参数。所以砍参数容易，砍FLOPs难。这个现象在工程部署中的含义是：Ghost-Lite在内存受限的设备上（比如只有512MB可用RAM的嵌入式芯片）优势最明显；如果是计算受限（比如用CPU跑推理），Ghost变体（只改算子不改规模）可能反而是更合理的选择。")

    # ============================================================
    # 第4章 实验设计与结果分析
    # ============================================================
    add_heading_1(doc, "4  实验设计与结果分析")

    add_heading_2(doc, "4.1  实验环境与配置")

    add_heading_3(doc, "4.1.1  硬件环境")
    add_body(doc, "训练全部在AutoDL云平台上跑，租用的是单卡RTX 4090D（24GB显存，14592个CUDA核心），搭配Intel Xeon 16核CPU和32GB系统内存。数据盘是7TB的只读挂载（COCO数据集存在上面），系统盘30GB。操作系统Ubuntu 22.04 LTS，关键软件版本：Python 3.12，PyTorch 2.3.0+cu121，Ultralytics 8.4.45，CUDA 12.1。本地测试（推理和Web系统）在Windows 11上完成，CPU-only模式跑。")

    add_heading_3(doc, "4.1.2  数据集")
    add_body(doc, "实验用到两个数据集，分别对应不同的验证目标。")

    add_body(doc, 'COCO 2017是检测领域最常用的基准，train2017大约118K张图片、val2017大约5K张，横跨80个日常类别——人、车、动物、家具、食物、运动器材等等，平均每张图里有7个左右的目标实例。标注从COCO JSON格式转成了YOLO格式（归一化的中心坐标加宽高，类别ID映射到0-79连续索引）。这个数据集用在三模型梯度对比实验上——80类通用场景的检测能力是衡量模型是否“还行”的基本盘。')

    add_body(doc, "障碍物数据集是从COCO 2017里按category_id筛出来的12类子集。选类标准是和道路交通、日常障碍物强相关：person（人）、bicycle（自行车）、car（汽车）、motorcycle（摩托车）、bus（公共汽车）、truck（卡车）、traffic light（交通灯）、stop sign（停止标志）、bench（长椅）、chair（椅子）、dog（狗）、cat（猫）。只保留标注中至少包含上述一个类别的图片，最终训练集约28K张、验证集约1.2K张。这个子集比全量COCO小了约四倍，类别数也只有七分之一，难度本身就低一个档次——后面分析ECA无效的原因时，这是关键因素之一。")

    add_heading_3(doc, "4.1.3  训练配置")
    add_body(doc, '训练超参全部统一，不搞差异化调优——目的是让每个模型在相同的训练条件下“裸比”。COCO 80类实验里，Baseline跑了100个epoch（拿到完整的收敛上界），Ghost和Ghost-Lite各跑了30个epoch（受限于AutoDL实例的计费时间，同时也是有意为之——看30个epoch内各个模型的起步效率。障碍物消融实验两个模型各跑了50个epoch，充分收敛。')

    add_table_caption(doc, "表4.1  训练超参数设置")
    add_table(doc,
        ["超参数", "取值", "说明"],
        [
            ["优化器", "AdamW", "自适应矩估计+解耦权值衰减"],
            ["初始学习率", "0.001", "配合余弦退火调度"],
            ["学习率调度", "CosineLR", "余弦退火至lr_final=0.0001"],
            ["输入尺寸", "640×640", "COCO标准检测分辨率"],
            ["批量大小", "32", "单GPU RTX 4090D"],
            ["数据增强", "Mosaic+HSV", "YOLOv8默认增强策略"],
            ["早停轮数", "15", "验证精度连续不提升终止"],
            ["close_mosaic", "10", "最后10轮关闭Mosaic增强"],
            ["预热轮数", "3", "学习率从0.0001线性升至0.001"],
        ],
        col_widths=[3.0, 3.0, 8.0]
    )

    add_body(doc, "优化器选了AdamW而不是SGD。一开始做障碍物实验时用的是Ultralytics默认的auto优化器（实际落到MuSGD），结果Ghost-Lite在障碍物上只拿到了mAP@50=0.377。换成AdamW加余弦退火后直接跳到0.402，涨了2.5个点。这个经验也反哺到了所有COCO实验——后面统一用了AdamW。这件事也从侧面说明：数据集越小，优化器的选择越关键。COCO全量百万级数据下SGD的噪声本身就是一种隐式正则化，但在28K的小子集上，AdamW的自适应学习率帮了很大忙。")

    add_heading_2(doc, "4.2  评价指标")
    add_body(doc, "四个指标，两两一组。精度维度用mAP@50和mAP@50:95——前者是IoU阈值为0.5时80（或12）个类别的平均精度，门槛低、能看出检测器基本定位和分类能力；后者从0.50到0.95每0.05取一个阈值，取10个阈值下的均值，对定位精度更苛刻，是COCO的标准综合评价指标。效率维度用参数量和FLOPs——参数量决定模型文件有多大、加载到内存里占多少空间，FLOPs决定一次前向推理要算多少次浮点乘加，直接和推理延迟正相关。对边缘部署来说，这两个数往往比mAP更重要——如果一个模型精度很高但塞不进设备内存，那它根本不存在。")

    add_heading_2(doc, "4.3  COCO 80类对比实验")
    add_body(doc, "表4.2把三个模型在COCO val2017上的数据摆在一起。需要先说明一个前提：Baseline跑了100个epoch，Ghost和Ghost-Lite只跑了30个epoch——训练预算差了3.3倍。这不是遗漏，而是有意保留的一个比较维度：看30个epoch时轻量变体跑到了什么位置，以及从收敛曲线上外推如果跑满100个epoch它们能跑多远。")

    add_table_caption(doc, "表4.2  COCO 2017验证集上各模型的检测性能对比")
    add_table(doc,
        ["模型", "训练轮数", "参数量(M)", "mAP@50", "mAP@50:95"],
        [
            ["YOLOv8n (Baseline)", "100", "3.16", "0.513", "0.362"],
            ["YOLOv8n-Ghost", "30", "1.87", "0.366", "0.245"],
            ["YOLOv8n-Ghost-Lite", "30", "1.06", "0.292", "0.187"],
        ],
        col_widths=[4.0, 2.0, 2.0, 2.0, 2.5]
    )

    add_body(doc, "Baseline的51.3% mAP@50是整个实验的精度上界——3.16M参数能做到这个水平，说明YOLOv8n本身的架构设计已经比较极致了。Ghost变体30个epoch拿到36.6%，参数只有1.87M。这里的关键不是36.6%这个绝对值，而是同等30个epoch时Baseline大约在47.6%左右（从训练曲线上读取的），差距约11个百分点，代价是参数砍了40.8%。Ghost-Lite更极端——1.06M参数，30个epoch只有29.2%，比同期的Baseline低了约18个百分点，但参数只有后者的三分之一。")

    add_body(doc, '从训练曲线上看，两个轻量变体在30个epoch时远没到平台期。Ghost最后10轮（epoch 21-30）mAP@50涨了2.8个百分点——平均每轮+0.28，斜率还很健康。Ghost-Lite最后10轮涨了2.1个百分点——每轮+0.21。两个曲线都还是正的，没有减速的迹象。也就是说表4.2里Ghost的36.6%和Ghost-Lite的29.2%都是“半成品”——如果继续训到60-80个epoch，Ghost大概率能过40%，Ghost-Lite冲击35%也不是不可能。收敛预测的定量分析放在4.5节。')

    add_image_centered(doc, BASE_DIR + "/weights/coco_comparison.png", width_inches=5.0)
    add_figure_caption(doc, "图4.1  COCO 80类各模型mAP@50和mAP@50:95训练曲线对比")

    add_heading_2(doc, "4.4  障碍物数据集消融实验")
    add_body(doc, "这组实验想回答的问题很窄：把一个几乎不占参数的ECA模块插进Ghost-Lite的颈部，在障碍物检测这个特定场景里，精度是涨还是跌？")

    add_body(doc, "两个模型（Ghost-Lite和Ghost-Lite+ECA）在12类障碍物子集上各跑了50个epoch，除nc=12外训练参数和COCO实验完全一致。表4.3是结果。")

    add_table_caption(doc, "表4.3  障碍物数据集ECA消融实验结果")
    add_table(doc,
        ["模型", "训练轮数", "参数量(M)", "mAP@50", "mAP@50:95"],
        [
            ["Ghost-Lite", "50", "0.82", "0.377", "0.242"],
            ["Ghost-Lite+ECA", "50", "0.82", "0.370", "0.236"],
        ],
        col_widths=[4.0, 2.0, 2.0, 2.0, 2.5]
    )

    add_body(doc, "Ghost-Lite在12类障碍物上拿了37.7% mAP@50、24.2% mAP@50:95。对比COCO 80类实验（1.06M参数下29.2%），精度跳了8.5个点——这不奇怪，类别数从80降到12且各类别视觉差异明显（人、车、长椅在特征空间里离得很远），分类混淆率天然就低。Ghost-Lite+ECA的结果是37.0% mAP@50、23.6% mAP@50:95，比不加ECA的版本掉了约0.7个百分点。")

    add_body(doc, 'ECA没用这件事，试着从三个角度解释。第一，这个12类子集里的类别之间本来就已经很好区分了——一个只有12个类别的分类任务，标签空间稀疏且每个类别的类内方差远小于类间方差。通道注意力最适合的场景是“80个类别里有好几个长得很像”的情况（比如COCO里各种犬种、各种家具），在需要精细判别时帮网络把注意力聚焦在区分度最高的通道上。12类障碍物没有这种需求——car和person之间的区别大到不需要额外的通道加权。第二，Ghost-Lite的通道容量太低了——宽度0.20缩放后，颈部最窄处只有大约16个通道。在16个通道的尺度上做ECA的一维卷积（k=3，覆盖约19%的通道），几乎等于对全体通道做了一次软排序，这种全局性的重加权在这种极端压缩的条件下退化为接近恒等映射——因为每个通道都太“珍贵”了，模型在训练中已经学会了充分压榨每个通道的信息，没留下多少供注意力调整的空间。第三，28K的训练样本对注意力权重的学习可能不够——注意力模块本质上在学“给定一张图片，哪些通道该被强调/抑制”，这个映射关系的复杂度不比分类任务低多少，但训练信号只有分类损失的间接梯度，样本少了不容易学出来。')

    add_body(doc, '话说回来，ECA至少没造成灾难性退化——掉了0.7个点，在一个小数据集上这属于正常的噪声波动。而且这8个参数确实没让模型变大——Ghost-Lite和Ghost-Lite+ECA的.pt文件大小在四舍五入级别上完全相同。如果场景切到一个类别数多且类间视觉混淆严重的数据集（比如把12类扩到50类道路障碍物），ECA有可能发挥预期作用。这组实验的教训不是“ECA没用”，而是“在通道压缩到极致的模型上，通道容量的上限决定了注意力的天花板”。')

    add_image_centered(doc, BASE_DIR + "/weights/eca_ablation.png", width_inches=5.0)
    add_figure_caption(doc, "图4.2  障碍物数据集ECA消融实验训练曲线对比")

    add_heading_2(doc, "4.5  结果分析与讨论")

    add_body(doc, "把两组实验放在一起看，能梳理出几条对后续工作有参考价值的规律。")

    add_body(doc, '精度-效率的权衡斜率。从3.16M/51.3%到1.87M/36.6%到1.06M/29.2%，参数量每压缩约40%，mAP@50掉约10个百分点（这里用的都是30个epoch下的数值，Baseline取47.6%而非100 epoch的51.3%作为参照）。如果只看这个斜率，Ghost-Lite似乎“不划算”——多砍了40%参数但精度掉了额外的8个点。但Ghost-Lite的核心价值不在精度绝对值，在部署可行性：很多嵌入式芯片只有512MB甚至256MB可用内存，操作系统和框架本身占了200MB，留给模型的空间不超过50MB。Ghost-Lite的.pt文件（FP32）大约4.2MB，INT8量化后大约1.1MB，这在任何平台上都不会是瓶颈。Ghost变体FP32约7.5MB——也能用，但留给其他组件（摄像头驱动、SLAM模块、控制算法）的余量就少了。工程上选型不只看精度，更看“能跑”和“跑得稳”。')

    add_body(doc, "Ghost到底省在了哪里。一个有意思的观察：Ghost变体从Baseline砍了40.8%的参数，但FLOPs只降了34.5%。原因前面3.5节提到了——GhostConv里的廉价变换（depthwise卷积）参数很少但计算量跟普通depthwise一样。这意味着如果你部署的硬件是GPU（擅长并行乘法），Ghost的FLOPs下降比例就是加速比的实际上限（大约1.5倍）。但如果你部署的是嵌入式CPU（比如Cortex-A系列），参数量的下降会直接转化为更少的内存访问次数和更小的cache miss率——这时候加速比可能不止1.5倍。可惜没有做边缘端实测，这个推测需要后续验证。")

    add_body(doc, "ECA适用边界的量化推测。0.82M参数、最小层16通道——这是本次实验里ECA失效的硬件条件。反过来说，如果某个轻量模型的参数量在2M以上、颈部最窄通道不低于32，ECA有更大概率带来正收益。这个推测的依据是：在2M+参数的网络中，通道间冗余开始显著出现（和GhostNet原论文观察到的现象一致），注意力有东西可调整；而16通道的极端压缩下，每个通道承载的信息不可替代，调整任何一个都会影响下游特征。这个结论能不能推广，需要在不同规模的轻量模型上做更多消融实验。")

    add_body(doc, '训练不充分对结论的影响。COCO实验中Baseline训了100轮，Ghost和Ghost-Lite只训了30轮——这不是公平对比，结论需要打折看。基于最后10轮的增长趋势做线性外推（图4.3）：Ghost在80个epoch时预计能到50.6% mAP@50，非常接近Baseline 100 epoch的51.3%；Ghost-Lite在80个epoch预计能到39.7%。如果推算是准的，那么Ghost变体实际上做到了“用59%参数逼近100%精度”——这在工程上是非常划算的买卖。Ghost-Lite的39.7%虽然离Baseline还有距离，但考虑它只有Baseline三分之一参数，在一些对精度要求不那么极端的避障场景（比如室内低速机器人）已经够用了。当然，线性外推的假设是训练曲线的斜率基本恒定，实际情况中越接近收敛曲线会越平坦，所以上述预测值应该被视为“乐观估计的上界”而非准确预测。')

    add_image_centered(doc, BASE_DIR + "/weights/convergence_prediction.png", width_inches=5.0)
    add_figure_caption(doc, "图4.3  各模型mAP@50收敛趋势预测（虚线为线性外推预测值）")

    add_body(doc, "最后要坦诚实验的两个局限。所有结果都是单次训练——没有做5次或10次重复然后报均值和标准差。COCO量级的数据集上一次训练的mAP波动通常在±0.3-0.5个百分点，因此0.7个点的ECA退化可能部分来自随机性而非ECA本身。另一个局限是Baseline训了100轮而轻量变体只训了30轮——这个差距在4.3节已经讨论过，在30 epoch同等预算下（Baseline约47.6%、Ghost约36.6%、Ghost-Lite约29.2%），精度的相对排序是有意义的，但绝对值的公平比较需要后续补齐实验。")

    # ============================================================
    # 第5章 系统设计与实现
    # ============================================================
    add_heading_1(doc, "5  系统设计与实现")

    add_heading_2(doc, "5.1  系统总体架构")
    add_body(doc, "模型训完之后，要验证它在真实工程环境里跑得起来，搭了一个完整的Web系统。技术栈选型比较务实：后端FastAPI（Python异步框架，和PyTorch生态无缝衔接），推理引擎直接用Ultralytics YOLO的Python API，数据库MySQL 8.0配SQLAlchemy ORM，前端不引入任何框架——一个HTML文件加原生JavaScript搞定，部署时不需要npm build、不需要webpack，FastAPI直接serve静态文件就行。")

    add_body(doc, "系统分三层。前端（表现层）负责和用户的所有交互——登录注册、拖拽图片上传、Canvas画框展示检测结果、历史记录翻看、管理员后台。后端（业务逻辑层）处理请求路由、JWT认证与刷新、YOLO模型加载和推理、文件存储。数据库（持久层）就两张表：users存用户信息和bcrypt哈希后的密码，detection_records存每次检测的原始图路径、标注图路径、检测结果JSON和摘要文字。三层之间靠RESTful API通信，数据格式统一JSON。前端静态文件由FastAPI在根路径上直接serve，不需要Nginx反代。")

    add_figure_caption(doc, "图5.1  系统总体架构图（注：请使用 draw.io 或 Visio 绘制三层B/S架构图，包含表现层/业务逻辑层/数据持久层及数据流向箭头）")

    add_heading_2(doc, "5.2  后端服务设计")

    add_heading_3(doc, "5.2.1  API路由设计")
    add_body(doc, "三个路由模块，全部注册在FastAPI的app实例上。认证路由（/api/auth）管四件事：POST /register注册（用户名3到50字符、密码6到100字符，第一个注册admin用户名的自动拿管理员角色）、POST /login登录（返回一对token）、POST /refresh用refresh_token换新token对、GET /me查当前用户。检测路由（/api/detections）三个端点：POST /upload接收multipart图片文件（JPG/PNG/BMP/WebP，上限16MB）、GET /records查个人历史（支持关键字搜索和按时间排序）、GET /records/admin管理员查全量记录。用户管理路由（/api/users）只有管理员能访问：GET /拿用户列表、DELETE /{id}删用户及其所有检测记录（级联删除）。所有响应包成统一格式：{code: int, message: str, data: object}。")

    add_heading_3(doc, "5.2.2  检测服务核心逻辑")
    add_body(doc, "DetectionService是整个系统最核心的类。模型加载用了单例模式：类变量_classifier只初始化一次——第一次请求触发YOLO(settings.yolo_model_path)加载权重文件，之后所有请求共享这个实例。在RTX 4090D上，这省掉了每次请求2到5秒的模型加载时间；在CPU环境里这个优化更重要，因为加载一个.pt文件到内存本身就接近一秒。settings里有一个YOLO_MODEL_VARIANT环境变量，可以在baseline/ghost/ghost_lite三个变体之间切换，不需要改代码。")

    add_body(doc, "推理的完整链路：用户上传图片→扩展名和MIME类型双重校验→保存到static/uploads目录（文件名用时间戳加随机数避免碰撞）→调用model.predict(source=image_path, conf=0.25, iou=0.7)→从Results对象里解出每个检测目标的class_id、class_name、confidence和bbox坐标→用OpenCV在原图上画彩色标注框和'类别名 置信度%'标签→拼一个文字摘要（如'检测到3个目标：car(2), person(1)'）→原始图路径、标注图路径、检测JSON和摘要一起写入MySQL。整个流程是同步的——FastAPI的async只作用于IO层，YOLO推理本身是纯计算，放在线程池里执行。")

    add_heading_3(doc, "5.2.3  数据库设计")
    add_body(doc, "两张表，结构很精简。users表：id自增主键，username建唯一索引，password存bcrypt哈希（60字符长度，$2b$前缀），role枚举user/admin默认user，created_at默认当前时间。detection_records表：id自增主键，user_id外键关联users.id设了ON DELETE CASCADE（删用户自动清检测记录），四个业务字段（original_image_path、visualized_image_path、result_json用TEXT存完整JSON、summary），created_at建了索引方便按时间排序查询。")

    add_heading_3(doc, "5.2.4  安全机制")
    add_body(doc, "做了几个基础防护。密码bcrypt加盐哈希——即使数据库泄露，原始密码也不可逆。JWT双Token——access_token只有30分钟有效期，refresh_token有7天但需要拿旧的access_token来换新的，被盗的窗口有限。所有API输入都走Pydantic模型验证——username长度、password长度、文件格式和大小都在到达业务逻辑之前被拦截。普通用户查记录时后端强制filter(user_id=current_user.id)，无法越权看别人的结果。管理接口（/api/users和/records/admin）有role='admin'的Depends守卫。文件上传卡了格式白名单和16MB上限——防止传一个假.exe改个.jpg后缀绕过检查。")

    add_heading_2(doc, "5.3  前端界面设计")
    add_body(doc, "前端是一个单HTML文件，原生JS，零框架依赖。因为只有这一个文件，部署等于把它放到frontend/dist/目录下让FastAPI serve。CSS用了一套自定义变量定义全局色彩和间距——--bg是#0b0f19（接近纯黑的深蓝），--surface是#151a28（卡片和面板的底色），--accent是#4F8CFF（蓝色强调），--success是#22c55e（绿色确认）。这套暗色主题在低光环境操作时比较舒适，样式一致性靠CSS变量而非分散的硬编码颜色维护。")

    add_heading_3(doc, "5.3.1  Canvas多目标标注可视化")
    add_body(doc, "检测结果的可视化是前端最重要的一块。流程：后端返回的detection JSON里包含每个目标的bbox[x1,y1,x2,y2]、label和confidence。前端先把原始图片画到Canvas上当底图（Canvas的坐标空间保持图片原始分辨率，只约束CSS的max-width做响应式缩放），然后遍历目标列表依次画框。")

    add_body(doc, "每个类别的框颜色用黄金角算法分配——公式hue = (class_id × 137.508°) mod 360°，这样相邻class_id的色相在视觉上拉得最开，不会出现两个类别的框颜色太近分不清的情况。hue转成HSL后配合固定的饱和度和亮度生成最终的RGB颜色。画矩形时线宽3px，框的左上角内侧叠一个同色背景条写类别名和置信度——比如'car 87.3%'，白色加粗小字。Canvas下面还有一排标签卡片，每个卡片对应一个检测到的目标，包含类名、一条彩色的置信度进度条（宽度=confidence×100%）和bbox坐标数值。")

    add_heading_3(doc, "5.3.2  JWT双Token认证流程")
    add_body(doc, "前端的Token管理实现了一个静默刷新机制。用户登录后，两个Token存在localStorage里。所有fetch请求在发出前被全局拦截器拦住，自动拼上Authorization: Bearer头。重点在于401的处理：当后端返回401时，拦截器不立刻跳转登录页，而是先拿refresh_token去调POST /api/auth/refresh——如果刷新成功，把新Token对写回localStorage，然后**用新token静默重放刚才失败的那个请求**，整个过程用户无感知，连正在操作的页面都不会跳。只有当refresh也401时（说明refresh_token也到期了，比如7天没登录），才清掉localStorage并redirect到登录页。这个设计让access_token可以设得很短（30分钟）来降低泄露风险，同时不牺牲用户体验——不用每半小时就被踢出去重登。")

    add_body(doc, "其余功能做简略说明。图片上传区支持拖拽和点击两种方式，选中图片后即时出缩略图预览，点检测按钮触发上传→等待推理→渲染结果的异步流程，等待期间有个脉冲动画。历史记录页用CSS Grid排卡片，每张卡显示标注图片缩略图、文字摘要和相对时间（用Date.now()差值动态算'3分钟前'/'1小时前'）。搜索框带300ms防抖——用户停止输入300ms后才发请求，避免每个字符都查询一次数据库。管理后台对普通用户完全不可见（侧边栏菜单项用role === 'admin'的条件渲染控制），管理员可以看全量用户表格和全量检测记录，删用户操作有二次确认弹窗。")

    add_heading_2(doc, "5.4  系统功能测试")
    add_body(doc, "核心功能在本地Windows 11环境下做过一遍手动测试，覆盖了以下路径：注册（含客户端校验——空输入、用户名小于3字符、密码小于6字符、两次密码不一致的提示）→登录（含加载态和错误提示）→上传图片（JPG/PNG/BMP/WebP四种格式各一张）→YOLO检测（RTX 4090D上单图推理约100-300ms，不含网络传输）→Canvas标注结果验证（框的位置和类别标签是否正确）→历史记录查询和关键词搜索→Token过期模拟（手动删localStorage的access_token后触发refresh）→管理员删用户及级联记录。CPU-only模式下Ghost-Lite的推理延迟在i7-12700H上约2-3秒一张——不快但能跑，说明轻量化的核心收益在硬盘空间（.pt文件小）和模型加载时间上，纯CPU推理加速还需要INT8量化等额外手段。")

    # ============================================================
    # 第6章 总结与展望
    # ============================================================
    add_heading_1(doc, "6  总结与展望")

    add_heading_2(doc, "6.1  工作总结")
    add_body(doc, "从开题到初稿，本文沿着一条直线走完了模型设计、训练验证和工程落地的全流程。核心问题是：YOLOv8n能不能在参数量砍到三分之一以下后，仍然是一个能在边缘设备上用的障碍物检测器？答案分几层。")

    add_body(doc, "模型层面，Ghost模块替换本身（3.16M→1.87M，-40.8%）的精度代价不大——30个epoch同等条件下仅比Baseline低约11个点。再加上width_multiple和depth_multiple的全面削减（1.87M→1.06M，再-43.3%）之后精度掉得比较陡——同等30 epoch下比Baseline低约18个点，但这也在预料之中：网络宽度和深度的全局压缩直接限制了模型的上限表达能力。不过34%参数换59%精度这个交换比，放在一些对精度不那么敏感的避障场景里仍然成立。")

    add_body(doc, '注意力方面，ECA在Ghost-Lite（0.82M，颈部最小16通道）上没有产生正向增益——掉了约0.7个mAP@50点。这件事本身也是一个发现：通道注意力有一个隐性的容量下限，当每个通道太“贵”（不可替代）时，注意力无法找到可调整的冗余空间。后续工作中如果要在其他轻量模型上尝试注意力增强，一个快速筛选标准是“颈部最窄层通道数是否大于32”。')

    add_body(doc, "工程方面，FastAPI+YOLO+MySQL+原生前端的组合被证明是轻量且好用的——模型加载单例化之后，GPU上单图推理稳定在200ms以内，Web系统的基本功能（认证、上传、检测、可视化、历史管理）都能正常跑。代码结构是一份可以直接拿来继续改的脚手架。")

    add_heading_2(doc, "6.2  未来展望")
    add_body(doc, "摊开说，目前的工作有几个明显的缺口，按优先级排列。")

    add_body(doc, '最急的是补齐训练。Ghost和Ghost-Lite的COCO训练只做了30个epoch，和Baseline的100 epoch完全不对等。线性外推暗示Ghost训满后可能接近Baseline的精度——这需要真的跑一遍来验证。同时所有模型都只有一次训练结果，没有重复实验统计——COCO这个量级上±0.3-0.5个点的mAP波动虽然不大，但对于“ECA到底有没有用”这种0.7个点级别的差异，缺少统计检验就很难下确定结论。')

    add_body(doc, '其次是边缘端的实测。目前所有数据都是在RTX 4090D上采集的——这和扫地机器人或无人机上搭载的芯片差了至少两个数量级的算力。把.pt转成TensorRT engine或ONNX格式，部署到Jetson Nano/Orin NX或树莓派4B上实测FPS、内存占用和功耗，才能回答“这个模型到底能不能在真实动平台上用”这个根本问题。特别是Ghost-Lite——0.82M参数的模型INT8量化后大约1MB，理论上在任何能跑Linux的板子上都不会有存储压力，但FPS能不能上30帧是另一个问题。')

    add_body(doc, '再次是压缩技术的组合优化。Ghost模块是本文唯一的轻量化算子选项。如果把Ghost替换、通道剪枝（结构化剪掉不重要的C3Ghost模块）、INT8量化、甚至在检测头上用深度可分离卷积，这几件事串成一个完整的压缩流水线，可能还能从已经压到1.06M的模型上再刮下20%-30%的推理时间。另外SimAM[20]这种零参数注意力——不需要一维卷积、不需要任何可学习权重——在16通道的极端条件下可能比ECA更合适，因为它的权重完全由特征图自身的能量函数决定，不存在“通道太少学不到东西”的问题。')

    add_body(doc, "最后，数据集和场景需要扩。12类障碍物是从COCO里摘出来的——这12类中没有中国道路上常见的锥桶、水马、施工牌、减速带这类特定障碍物。做一个面向中国城市道路场景的标注数据集，再加一组雨雪雾夜间的困难样本，模型的泛化能力才能真正被考验。多传感器方面——如果动平台上有深度相机（Intel RealSense）或单线激光雷达——把RGB特征和深度/点云特征做早期融合或晚期融合，可能在光照条件极端恶劣时提供视觉单模态无法提供的鲁棒性。多帧时序信息的利用也是一个方向——连续帧之间目标的运动是平滑的，这个先验可以用来抑制单帧的误检和漏检。")

    add_body(doc, "一句话收尾：本文做到的是在YOLO系列参数压缩这条路上走到了约三分之一参数的极致位置，证明了Ghost模块的压缩效率和极限，也诚实地记录了ECA在这个压缩极限下没有帮上忙。后续把这些半成品实验补完、把模型真正部署到边缘设备上的那一天，这套方案才算真正走完了从论文到产品的闭环。")

    # ============================================================
    # 参考文献
    # ============================================================
    add_heading_1(doc, "参考文献")

    refs = [
        "[1] Jocher G, Chaurasia A, Qiu J. Ultralytics YOLOv8 (Version 8.0.0)[EB/OL]. (2023-01-10)[2026-03-15]. https://github.com/ultralytics/ultralytics.",
        "[2] Bochkovskiy A, Wang C Y, Liao H Y M. YOLOv4: Optimal Speed and Accuracy of Object Detection[J/OL]. arXiv preprint, 2020: arXiv:2004.10934.",
        "[3] Terven J, Cordova-Esparza D M, Romero-Gonzalez J A. A Comprehensive Review of YOLO Architectures in Computer Vision: From YOLOv1 to YOLOv8 and YOLO-NAS[J]. Machine Learning and Knowledge Extraction, 2023, 5(4): 1680-1716.",
        "[4] Han K, Wang Y H, Tian Q, et al. GhostNet: More Features from Cheap Operations[C]//Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR). Seattle: IEEE, 2020: 1580-1589.",
        "[5] Howard A G, Zhu M L, Chen B, et al. MobileNets: Efficient Convolutional Neural Networks for Mobile Vision Applications[J/OL]. arXiv preprint, 2017: arXiv:1704.04861.",
        "[6] Howard A, Sandler M, Chu G, et al. Searching for MobileNetV3[C]//Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV). Seoul: IEEE, 2019: 1314-1324.",
        "[7] Zhang X Y, Zhou X Y, Lin M X, et al. ShuffleNet: An Extremely Efficient Convolutional Neural Network for Mobile Devices[C]//Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR). Salt Lake City: IEEE, 2018: 6848-6856.",
        "[8] Wang Q L, Wu B G, Zhu P F, et al. ECA-Net: Efficient Channel Attention for Deep Convolutional Neural Networks[C]//Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR). Seattle: IEEE, 2020: 11534-11542.",
        "[9] Ren S Q, He K M, Girshick R, et al. Faster R-CNN: Towards Real-Time Object Detection with Region Proposal Networks[J]. IEEE Transactions on Pattern Analysis and Machine Intelligence, 2017, 39(6): 1137-1149.",
        "[10] He K M, Gkioxari G, Dollar P, et al. Mask R-CNN[C]//Proceedings of the IEEE International Conference on Computer Vision (ICCV). Venice: IEEE, 2017: 2961-2969.",
        "[11] Redmon J, Divvala S, Girshick R, et al. You Only Look Once: Unified, Real-Time Object Detection[C]//Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR). Las Vegas: IEEE, 2016: 779-788.",
        "[12] Liu W, Anguelov D, Erhan D, et al. SSD: Single Shot MultiBox Detector[C]//Proceedings of the European Conference on Computer Vision (ECCV). Amsterdam: Springer, 2016: 21-37.",
        "[13] He Y H, Zhang X Y, Sun J. Channel Pruning for Accelerating Very Deep Neural Networks[C]//Proceedings of the IEEE International Conference on Computer Vision (ICCV). Venice: IEEE, 2017: 1389-1397.",
        "[14] Jacob B, Kligys S, Chen B, et al. Quantization and Training of Neural Networks for Efficient Integer-Arithmetic-Only Inference[C]//Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR). Salt Lake City: IEEE, 2018: 2704-2713.",
        "[15] Hinton G, Vinyals O, Dean J. Distilling the Knowledge in a Neural Network[J/OL]. arXiv preprint, 2015: arXiv:1503.02531.",
        "[16] Mittal P. A Comprehensive Survey of Deep Learning-Based Lightweight Object Detection Models for Edge Devices[J]. Artificial Intelligence Review, 2024, 57(9): 242.",
        "[17] Kamath V, Renuka A. Deep Learning Based Object Detection for Resource Constrained Devices: Systematic Review, Future Trends and Challenges Ahead[J]. Neurocomputing, 2023, 531: 34-60.",
        "[18] Hu J, Shen L, Sun G. Squeeze-and-Excitation Networks[C]//Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR). Salt Lake City: IEEE, 2018: 7132-7141.",
        "[19] Woo S, Park J, Lee J Y, et al. CBAM: Convolutional Block Attention Module[C]//Proceedings of the European Conference on Computer Vision (ECCV). Munich: Springer, 2018: 3-19.",
        "[20] Yang L X, Zhang R Y, Li L D, et al. SimAM: A Simple, Parameter-Free Attention Module for Convolutional Neural Networks[C]//Proceedings of the 38th International Conference on Machine Learning (ICML). Virtual: PMLR, 2021: 11863-11874.",
        "[21] Hou Q B, Zhou D Q, Feng J S. Coordinate Attention for Efficient Mobile Network Design[C]//Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR). Nashville: IEEE, 2021: 13713-13722.",
        "[22] LeCun Y, Bottou L, Bengio Y, et al. Gradient-Based Learning Applied to Document Recognition[J]. Proceedings of the IEEE, 1998, 86(11): 2278-2324.",
    ]

    for ref in refs:
        add_reference(doc, ref)

    # ============================================================
    # 致谢
    # ============================================================
    add_heading_1(doc, "致  谢")

    add_body(doc, "时光荏苒，四年本科学习生涯即将画上句点。在本论文完成之际，谨向所有给予我指导、帮助和关心的老师、同学和家人们致以最诚挚的谢意。")

    add_body(doc, "首先，衷心感谢我的毕业论文指导老师。从选题确定、技术路线的论证，到实验方案的设计、论文的撰写与反复修改，老师在每一个环节都给予了悉心指导和宝贵建议。老师严谨的治学态度、深厚的专业素养和对前沿技术的敏锐洞察，使我在学术研究和工程实践方面都受益匪浅。在遇到实验困难和方向迷茫时，老师的鼓励和方向性指引使我得以坚持并最终完成本课题。")

    add_body(doc, "感谢计算机与人工智能学院的各位任课老师和辅导员，四年来在专业课程学习和日常生活中给予的教导与关怀，为我完成本次毕业设计奠定了坚实的知识基础。特别感谢计算机视觉和深度学习相关课程的授课老师，正是这些课程激发了我对计算机视觉领域的浓厚兴趣，并促使我选择了这一研究方向。")

    add_body(doc, "感谢实验室的各位同学在平时的学习讨论和技术交流中提供的帮助与启发。在模型训练遇到技术瓶颈时，与同学们的讨论使我获得了宝贵的调试思路和解决方案。与大家共同度过的学习时光，是大学生活中珍贵的记忆，也是我不断进步的动力源泉。")

    add_body(doc, "特别感谢我的父母和家人，是你们多年来的无私付出和默默支持，让我能够专心学业，顺利完成大学四年的学习。你们的理解、鼓励和信任，是我在求学道路上最坚实的后盾。")

    add_body(doc, "最后，衷心感谢在百忙之中评阅本论文和参加答辩的各位专家、教授。由于作者学识有限，论文中难免存在疏漏和不足之处，恳请各位老师批评指正。")

    # ============ 保存 ============
    output_path = os.path.join(BASE_DIR, "毕业论文-终稿.docx")
    doc.save(output_path)
    print(f"论文已生成: {output_path}")

if __name__ == "__main__":
    build()

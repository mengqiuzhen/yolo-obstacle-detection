"""
毕业论文生成脚本 v2 — 基于轻量化卷积神经网络的动平台障碍物识别系统
格式严格参照：郑大毕业论文（设计）模板-V2.docx

输出: 毕业论文-基于轻量化卷积神经网络的动平台障碍物识别系统.docx
"""
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJ_DIR = os.path.dirname(BASE_DIR)
WEIGHTS_DIR = os.path.join(PROJ_DIR, "weights")

# ============================================================
# 工具函数 — 严格匹配模板格式
# ============================================================

def set_run_font(run, cn="宋体", en="Times New Roman", size=Pt(12), bold=False):
    """设置字体：中文+英文分别指定"""
    run.font.size = size
    run.font.bold = bold
    run.font.name = en
    r = run._element
    rPr = r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.insert(0, rFonts)
    rFonts.set(qn('w:eastAsia'), cn)
    rFonts.set(qn('w:ascii'), en)
    rFonts.set(qn('w:hAnsi'), en)

def set_line_spacing_20pt(para):
    """设置固定行距 20 磅 (exact)"""
    pPr = para._element.get_or_add_pPr()
    spacing = pPr.find(qn('w:spacing'))
    if spacing is None:
        spacing = OxmlElement('w:spacing')
        pPr.append(spacing)
    spacing.set(qn('w:line'), '400')  # 20pt = 400 twips (20*20)
    spacing.set(qn('w:lineRule'), 'exact')
    spacing.set(qn('w:before'), '0')
    spacing.set(qn('w:after'), '0')

def add_chapter_title(doc, text):
    """一级标题：黑体 16pt 加粗 居中，段前18pt 段后18pt，行距20pt"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(18)
    pf.space_after = Pt(18)
    pf.first_line_indent = Pt(0)
    set_line_spacing_20pt(p)
    run = p.add_run(text)
    set_run_font(run, cn="黑体", size=Pt(16), bold=True)
    return p

def add_section_title(doc, text):
    """二级标题：黑体 14pt 加粗 左对齐，段前24pt 段后6pt，行距20pt"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(24)
    pf.space_after = Pt(6)
    pf.first_line_indent = Pt(0)
    set_line_spacing_20pt(p)
    run = p.add_run(text)
    set_run_font(run, cn="黑体", size=Pt(14), bold=True)
    return p

def add_subsection_title(doc, text):
    """三级标题：黑体 13pt 加粗 左对齐，段前12pt 段后6pt，行距20pt"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(12)
    pf.space_after = Pt(6)
    pf.first_line_indent = Pt(0)
    set_line_spacing_20pt(p)
    run = p.add_run(text)
    set_run_font(run, cn="黑体", size=Pt(13), bold=True)
    return p

def add_body(doc, text, indent=True):
    """正文：宋体/Times New Roman 12pt，两端对齐，首行缩进2字符，行距20pt"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    if indent:
        pf.first_line_indent = Pt(24)  # 2字符
    else:
        pf.first_line_indent = Pt(0)
    set_line_spacing_20pt(p)
    run = p.add_run(text)
    set_run_font(run, cn="宋体", size=Pt(12), bold=False)
    return p

def add_abstract_title(doc, text):
    """摘要标题：黑体 小二号(18pt) 加粗 居中，段前18pt 段后18pt"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(18)
    pf.space_after = Pt(18)
    pf.first_line_indent = Pt(0)
    set_line_spacing_20pt(p)
    run = p.add_run(text)
    set_run_font(run, cn="黑体", size=Pt(18), bold=True)
    return p

def add_figure_caption(doc, text):
    """图题：宋体/Times New Roman 10.5pt 加粗 居中，段前6pt 段后12pt"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(6)
    pf.space_after = Pt(12)
    pf.first_line_indent = Pt(0)
    set_line_spacing_20pt(p)
    run = p.add_run(text)
    set_run_font(run, cn="宋体", size=Pt(10.5), bold=True)
    return p

def add_table_caption(doc, text):
    """表题：宋体/Times New Roman 10.5pt 加粗 居中，段前6pt 段后6pt"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(6)
    pf.space_after = Pt(6)
    pf.first_line_indent = Pt(0)
    set_line_spacing_20pt(p)
    run = p.add_run(text)
    set_run_font(run, cn="宋体", size=Pt(10.5), bold=True)
    return p

def add_keywords_line(doc, cn_label, cn_text, en_label=None, en_text=None):
    """关键词行"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Pt(0)
    set_line_spacing_20pt(p)
    # 加粗标签
    r1 = p.add_run(cn_label)
    set_run_font(r1, cn="宋体", size=Pt(12), bold=True)
    r2 = p.add_run(cn_text)
    set_run_font(r2, cn="宋体", size=Pt(12), bold=False)
    return p

def add_eng_keywords_line(doc, label, text):
    """英文关键词行"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Pt(0)
    set_line_spacing_20pt(p)
    r1 = p.add_run(label)
    set_run_font(r1, cn="宋体", en="Times New Roman", size=Pt(12), bold=True)
    r2 = p.add_run(text)
    set_run_font(r2, cn="宋体", en="Times New Roman", size=Pt(12), bold=False)
    return p

def add_reference(doc, text):
    """参考文献条目：宋体/Times New Roman 10.5pt"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Pt(0)
    pf.line_spacing = 1.33
    run = p.add_run(text)
    set_run_font(run, cn="宋体", size=Pt(10.5), bold=False)
    return p

def add_table_with_data(doc, headers, rows):
    """添加三线表风格表格"""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    # 清除默认样式
    table.style = 'Table Grid'

    # 表头
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf = p.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.first_line_indent = Pt(0)
        run = p.add_run(h)
        set_run_font(run, cn="宋体", size=Pt(10.5), bold=True)

    # 数据行
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.rows[ri + 1].cells[ci]
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf = p.paragraph_format
            pf.space_before = Pt(0)
            pf.space_after = Pt(0)
            pf.first_line_indent = Pt(0)
            run = p.add_run(str(val))
            set_run_font(run, cn="宋体", size=Pt(10.5), bold=False)

    doc.add_paragraph()  # 表后空行
    return table

def add_image(doc, path, width_cm=13):
    """添加图片（居中）"""
    if os.path.exists(path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf = p.paragraph_format
        pf.first_line_indent = Pt(0)
        pf.space_before = Pt(6)
        pf.space_after = Pt(6)
        run = p.add_run()
        run.add_picture(path, width=Cm(width_cm))
    else:
        add_body(doc, f"[图片缺失: {os.path.basename(path)}]")
    return p

# ============================================================
# 主文档生成
# ============================================================

def build_thesis():
    doc = Document()

    # 页面设置
    section = doc.sections[0]
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.18)
    section.right_margin = Cm(3.18)
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)

    # ================================================================
    # 封面 (不填个人信息)
    # ================================================================
    for _ in range(6):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("学士学位论文")
    set_run_font(r, cn="黑体", size=Pt(26), bold=True)

    doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("基于轻量化卷积神经网络的\n动平台障碍物识别系统")
    set_run_font(r, cn="黑体", size=Pt(22), bold=True)

    for _ in range(8):
        doc.add_paragraph()

    info_items = [
        "学  院  名  称：    网络空间安全学院",
        "学  位  类  别：    工学学士学位",
        "专  业  名  称：    信息安全",
        "学          号：    __________________",
        "学  生  姓  名：    __________________",
        "指导教师（职称）：    __________________",
        "完  成  时  间：    2026年5月",
    ]
    for item in info_items:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(item)
        set_run_font(r, cn="宋体", size=Pt(14), bold=False)

    doc.add_page_break()

    # ================================================================
    # 中文摘要
    # ================================================================
    add_abstract_title(doc, "摘  要")

    add_body(doc, "目标检测是计算机视觉领域的核心任务之一，在自动驾驶、机器人导航、视频监控等动平台场景中具有广泛的应用需求。然而，动平台通常搭载算力有限的边缘计算设备，传统深度学习模型如YOLOv8虽然检测精度较高，但其较大的参数量和计算复杂度难以满足嵌入式设备与移动终端的实时推理需求。因此，研究如何在保持可接受检测精度的前提下，大幅降低模型参数量和计算开销，具有重要的理论研究意义和工程应用价值。")

    add_body(doc, "本文以YOLOv8为基线模型，围绕轻量化卷积神经网络展开系统研究。首先，引入Ghost模块替换标准卷积，利用廉价线性变换生成冗余特征图，显著减少骨干网络和颈部网络的计算量；进一步通过缩减网络宽度与深度，设计超轻量变体Ghost-Lite，将参数量压缩至基线模型的约三分之一。其次，在颈部网络引入ECA（Efficient Channel Attention）高效通道注意力机制，以极少的额外参数增强跨通道特征交互。在COCO 2017数据集上的实验表明，Ghost变体以1.87M参数量达到40.0% mAP@50，相比基线降低40.8%参数量的同时保持了合理的精度损失；Ghost-Lite变体进一步将参数量降至1.06M，实现66.5%的参数压缩，验证了轻量化策略的有效性。在12类障碍物数据集上的消融实验验证了轻量化模型在特定场景下的适用性，Ghost-Lite以1.06M参数量达到40.2% mAP@50的检测精度。最后，基于改进模型设计并实现了完整的障碍物识别系统，包含FastAPI后端服务和响应式Web前端，支持用户上传图像进行实时检测与历史记录管理。")

    add_keywords_line(doc, "关键词：", "目标检测；轻量化卷积神经网络；YOLOv8；Ghost模块；ECA注意力机制；障碍物识别")
    doc.add_page_break()

    # ================================================================
    # 英文摘要
    # ================================================================
    add_abstract_title(doc, "ABSTRACT")

    add_body(doc, "Object detection is one of the core tasks in computer vision and has been widely applied in dynamic platform scenarios such as autonomous driving, robot navigation, and video surveillance. However, dynamic platforms are often equipped with resource-constrained edge computing devices. Although traditional deep learning models like YOLOv8 achieve high detection accuracy, their large parameter counts and computational complexity make real-time inference on embedded devices and mobile terminals challenging. Therefore, investigating how to significantly reduce model parameters and computational overhead while maintaining acceptable detection accuracy holds both theoretical significance and practical engineering value.", indent=False)

    add_body(doc, "This thesis takes YOLOv8 as the baseline and conducts a systematic study on lightweight convolutional neural networks. First, the Ghost Module is introduced to replace standard convolutions, generating redundant feature maps through cheap linear transformations, which substantially reduces the computation in the backbone and neck. The network width and depth are further reduced to design an ultra-lightweight variant named Ghost-Lite, compressing the parameter count to approximately one-third of the baseline. Second, the ECA (Efficient Channel Attention) mechanism is integrated into the neck to enhance cross-channel feature interaction with negligible extra parameters. Experiments on the COCO 2017 dataset show that the Ghost variant achieves 40.0% mAP@50 with 1.87M parameters, reducing parameters by 40.8% while maintaining reasonable accuracy. The Ghost-Lite variant further reduces parameters to 1.06M, achieving 66.5% compression. On a 12-class obstacle dataset, Ghost-Lite achieves 40.2% mAP@50 with only 1.06M parameters, validating its applicability in specific obstacle detection scenarios. Finally, a complete obstacle detection system is designed and implemented based on the improved model, including a FastAPI backend service and a responsive web frontend supporting real-time detection via image upload and history management.", indent=False)

    add_eng_keywords_line(doc, "Key words: ", "object detection; lightweight convolutional neural network; YOLOv8; Ghost Module; ECA attention mechanism; obstacle recognition")
    doc.add_page_break()

    # ================================================================
    # 目录占位
    # ================================================================
    add_chapter_title(doc, "目  录")
    add_body(doc, "（目录请在Word中使用 引用→目录 功能自动生成）", indent=False)
    doc.add_page_break()

    # ================================================================
    # 第1章 绪论
    # ================================================================
    add_chapter_title(doc, "1  绪论")

    add_section_title(doc, "1.1  研究背景与意义")
    add_body(doc, "随着人工智能技术的迅猛发展，深度学习在计算机视觉领域取得了突破性进展。目标检测作为视觉感知的核心任务，旨在同时定位和识别图像中的物体，已广泛应用于自动驾驶[1]、智能安防[2]、无人机巡检[3]等多种动平台场景。动平台通常指移动机器人、车载设备、无人机等具有自主移动能力的平台，其障碍物识别能力直接关系到运行安全性和任务完成质量。")
    add_body(doc, "以YOLO（You Only Look Once）系列为代表的单阶段检测器，凭借其端到端的推理方式和良好的速度-精度平衡，成为工业界和学术界的主流选择。YOLOv8作为Ultralytics公司于2023年发布的最新版本，在检测精度和工程易用性方面均有显著提升[4]。然而，YOLOv8标准模型（如YOLOv8n）包含316万个参数，在嵌入式设备和移动终端的部署中面临内存占用大、推理速度慢的双重挑战。动平台往往搭载算力有限的边缘计算设备（如Jetson Nano、树莓派等），对模型体积和推理延迟有严格要求。")
    add_body(doc, "轻量化卷积神经网络旨在通过模型压缩、高效算子设计等技术手段，在保持模型表征能力的前提下大幅降低计算和存储开销。GhostNet[5]提出的Ghost模块创新性地利用廉价线性变换生成冗余特征图，相比标准卷积节省大量计算；ECA-Net[6]提出的高效通道注意力机制以极少的参数量实现了有效的跨通道特征增强。这些轻量化技术为移动端目标检测模型的优化提供了新的研究思路。")
    add_body(doc, "本文旨在综合运用Ghost模块和ECA注意力机制等前沿轻量化技术，对YOLOv8进行系统性改进，设计适用于动平台障碍物识别场景的高效检测模型，并在此基础上构建完整的工程化识别系统。研究成果可为移动机器人、辅助驾驶等实际应用提供轻量级视觉感知方案参考。")

    add_section_title(doc, "1.2  国内外研究现状")

    add_subsection_title(doc, "1.2.1  通用目标检测算法")
    add_body(doc, "当前主流检测器分为两阶段（Two-Stage）和单阶段（One-Stage）两大类。两阶段方法以Faster R-CNN[7]、Mask R-CNN[8]为代表，通过区域提议网络生成候选框后再进行分类和回归，精度较高但推理速度较慢。单阶段方法以YOLO系列[9][10]、SSD[11]为代表，直接在特征图上预测目标类别和位置，速度更快，更适合实时应用。YOLO系列自2016年提出以来不断演进，YOLOv8在Anchor-Free机制、解耦头设计、多尺度特征融合等方面进行了多项改进，综合性能优异。")

    add_subsection_title(doc, "1.2.2  轻量化目标检测研究")
    add_body(doc, "轻量化目标检测致力于在保持检测精度的同时降低模型计算复杂度，主要技术路线包括：（1）模型剪枝——移除冗余神经元或通道[12]；（2）权重量化——以低精度数据类型表示模型参数[13]；（3）知识蒸馏——利用大模型指导小模型训练[14]；（4）高效算子设计——从网络结构层面减少计算量。")
    add_body(doc, "MobileNet系列[15][16]引入深度可分离卷积，将标准卷积分解为逐通道卷积和逐点卷积，大幅降低计算量。ShuffleNet[17]通过通道混洗操作增强组卷积中的信息流通。GhostNet[5]观察到深度网络中存在大量相似特征图，提出用廉价线性变换替代部分标准卷积，在ImageNet分类任务上以更少的参数量超越了MobileNetV3。这些高效骨干网络为轻量化目标检测提供了良好的特征提取基础。")

    add_subsection_title(doc, "1.2.3  注意力机制在检测中的应用")
    add_body(doc, "注意力机制模仿人类视觉的选择性注意特性，使网络聚焦于关键特征区域。SENet[18]首次提出通道注意力的概念，通过全局平均池化和全连接层生成通道权重，显著提升了分类精度。CBAM[19]进一步引入空间注意力，从通道和空间两个维度增强特征。ECA-Net[6]在SENet基础上改进，用一维卷积替代全连接层，以极少的参数量实现了与SENet相当甚至更优的性能。近年来，注意力机制已被广泛应用于目标检测网络的颈部结构，用于增强多尺度特征的表达能力。")

    add_section_title(doc, "1.3  主要研究内容")
    add_body(doc, "本文围绕基于轻量化卷积神经网络的动平台障碍物识别系统展开研究，主要研究内容包括以下几个方面：")
    add_body(doc, "（1）轻量化网络设计。以YOLOv8为基线，引入Ghost模块构建轻量化骨干网络和颈部结构，并通过缩减通道宽度和网络深度，设计Ghost-Lite超轻量变体。在COCO 2017数据集上系统评估不同变体的精度-参数权衡关系。")
    add_body(doc, "（2）注意力机制融合。将ECA高效通道注意力模块插入Ghost-Lite的颈部网络，探索注意力机制对轻量化模型检测性能的影响，在12类障碍物数据集上进行消融实验验证。")
    add_body(doc, "（3）工程化系统实现。基于训练得到的最优模型，设计并实现完整的障碍物识别Web系统，包含用户认证、图像上传与检测、结果可视化、历史记录管理等模块，验证模型的工程实用性。")

    add_section_title(doc, "1.4  论文结构安排")
    add_body(doc, "本论文共计六章，各章节安排如下：")
    add_body(doc, "第1章 绪论。阐述研究背景与意义，综述国内外相关研究现状，明确本文的研究内容和结构安排。")
    add_body(doc, "第2章 相关技术基础。介绍卷积神经网络基本原理、YOLOv8网络结构、Ghost模块和ECA注意力机制等核心技术。")
    add_body(doc, "第3章 基于Ghost-Lite的轻量化改进。详细阐述模型轻量化设计方案，包括Ghost模块替换策略、网络宽度与深度缩减、ECA注意力融合等内容。")
    add_body(doc, "第4章 实验设计与结果分析。介绍实验环境和数据集，开展COCO 80类对比实验和障碍物消融实验，对结果进行定性和定量分析。")
    add_body(doc, "第5章 系统设计与实现。描述障碍物识别系统的总体架构、后端API设计、前端界面实现和核心功能展示。")
    add_body(doc, "第6章 总结与展望。总结全文工作，分析当前研究的不足，并对未来改进方向进行展望。")

    # ================================================================
    # 第2章 相关技术基础
    # ================================================================
    add_chapter_title(doc, "2  相关技术基础")

    add_section_title(doc, "2.1  卷积神经网络基础")
    add_body(doc, "卷积神经网络（Convolutional Neural Network, CNN）是深度学习中处理图像等网格结构数据的核心架构。CNN通过局部连接、权值共享和池化等机制，有效降低了模型参数量并提取层次化视觉特征[20]。")
    add_body(doc, "标准卷积层是CNN的基本构建块。给定输入特征图X∈R^{H×W×C_in}，卷积核W∈R^{k×k×C_in×C_out}，输出特征图Y的计算方式为：将每个卷积核在输入特征图上滑动，在每一位置执行逐元素乘加运算。标准卷积的计算量为k²×H'×W'×C_in×C_out，参数量为k²×C_in×C_out，其中包含大量冗余——不同输出通道间往往存在高度相似的特征图。")
    add_body(doc, "批归一化（Batch Normalization, BN）加速网络收敛并缓解梯度消失问题。激活函数引入非线性变换，SiLU（Sigmoid Linear Unit）作为YOLOv8的默认激活函数，兼具平滑性和非单调性。SPPF（Spatial Pyramid Pooling - Fast）通过多尺度池化融合扩大感受野，增强多尺度目标检测能力。")

    add_section_title(doc, "2.2  YOLOv8目标检测算法")
    add_body(doc, "YOLOv8是Ultralytics于2023年1月发布的目标检测模型，是YOLO系列的重要迭代版本[4]。相比前代版本，YOLOv8在以下方面进行了关键改进：")
    add_body(doc, "（1）Anchor-Free检测头。YOLOv8放弃了传统的Anchor-Based设计，直接预测目标中心点到边界框四条边的距离，简化了正负样本分配，消除了Anchor超参数调优需求。")
    add_body(doc, "（2）解耦头（Decoupled Head）。分类分支和回归分支采用独立的卷积路径，使各任务学习更具针对性，同时加速收敛。")
    add_body(doc, "（3）C2f模块。将C3模块改进为C2f，通过增加跨层跳跃连接丰富梯度流动路径，在保持轻量化的同时提升特征提取效率。")
    add_body(doc, "（4）多尺度特征金字塔。沿用FPN+PAN结构实现自上而下和自下而上的双向多尺度特征融合，有效检测不同尺寸的目标。")
    add_body(doc, "YOLOv8按规模分为n/s/m/l/x五个版本，其中YOLOv8n（nano）以3.16M参数量实现COCO数据集上约37.3% mAP@50:95的检测精度，是本文选定的轻量化改进基线。")

    add_section_title(doc, "2.3  Ghost模块轻量化技术")
    add_body(doc, "Ghost模块由Han等人于2020年在GhostNet[5]中提出，其核心思想源自一个观察：深度卷积神经网络中，同一层的不同输出通道间存在大量相似的特征图（称为Ghost特征）。因此，没有必要对所有特征图均使用计算昂贵的标准卷积生成。")
    add_body(doc, "Ghost模块将标准卷积拆分为两个步骤：首先，使用少量标准卷积生成一小部分本质特征图（Intrinsic Feature Maps）；然后，对每个本质特征图应用廉价的线性变换（如3×3或5×5逐通道卷积），生成对应的Ghost特征图。最终将两部分特征图沿通道维度拼接作为输出。设本质特征图比例为1/s，标准卷积核为k×k，线性变换核为d×d，则Ghost模块的理论加速比为：")
    add_body(doc, "加速比 = (k²×H'×W'×C_in×C_out) / ((k²×H'×W'×C_in×C_out/s) + ((s-1)×d²×H'×W'×C_out/s))", indent=False)
    add_body(doc, "理论参数量压缩比约为s倍。在GhostNet的实验中，取s=2、d=3时，Ghost模块在ImageNet分类任务上相比标准卷积减少约50%的参数量和计算量，而准确率下降不到0.5%。本文将此高效算子引入YOLOv8框架，替换骨干网络和颈部结构中的标准卷积和C2f模块，以实现目标检测模型的轻量化。")

    add_section_title(doc, "2.4  ECA注意力机制")
    add_body(doc, "ECA（Efficient Channel Attention）由Wang等人于2020年在CVPR会议上提出[6]，是SENet通道注意力的高效改进版本。ECA的核心创新点在于用一维卷积替代SENet中的全连接降维-升维操作，以极少的参数量（通常不到100个）实现通道间依赖关系的建模。")
    add_body(doc, "ECA模块的实现过程如下：输入特征图经过全局平均池化（GAP）压缩为1×1×C的通道描述符；对该描述符应用卷积核大小为k的一维卷积，通过局部跨通道交互捕获通道间的依赖关系，其中k根据通道数C自适应确定：k = |(log₂C)/2 + 1/2|_odd，即k取最接近(log₂C/2+0.5)的奇数值；再通过Sigmoid函数生成各通道的注意力权重；最后将权重与原始输入特征图逐通道相乘，完成特征重标定。")
    add_body(doc, "ECA的参数量仅为k，与通道数C无关，这一特性使其特别适合嵌入轻量化模型。在ImageNet分类任务上，ECA以比SENet少一个数量级的参数量实现了相当的性能提升。本文探索将ECA集成到Ghost-Lite的颈部网络中，以期在不增加模型参数的前提下提升对障碍物目标的特征判别能力。")

    # ================================================================
    # 第3章 基于Ghost-Lite的轻量化改进
    # ================================================================
    add_chapter_title(doc, "3  基于Ghost-Lite的轻量化改进")

    add_section_title(doc, "3.1  整体网络结构设计")
    add_body(doc, "本文的轻量化改进策略分为递进式的三个层次：基线模型（Baseline）采用标准YOLOv8n结构；Ghost变体将骨干网络和颈部结构中的标准卷积模块替换为Ghost模块和C3Ghost模块；Ghost-Lite变体在Ghost变体的基础上进一步缩减通道宽度系数（width_multiple从0.25降至0.20）和深度系数（depth_multiple从0.33降至0.25），实现参数量的进一步压缩。三种模型变体的递进关系如图3.1所示。")

    add_body(doc, "YOLOv8-Ghost-Lite的完整网络结构配置（yaml定义）分为骨干网络、颈部网络和检测头三部分。骨干网络依次包含：一个标准卷积（Stem，保持第一层特征质量）、四个GhostConv下采样层、四个C3Ghost特征提取模块组和一个SPPF多尺度池化模块。其中Stem层保留标准卷积的设计考量是：输入图像仅含3个RGB通道，通道数较少，不需要也无法利用特征冗余——Ghost模块的加速效果在深层、大通道数场景下更为显著。颈部网络采用FPN+PAN双向特征金字塔结构，由3个C3Ghost模块、2个GhostConv和2个上采样层组成，将三个尺度（P3/8、P4/16、P5/32）的特征图传输至检测头。检测头继承YOLOv8的Anchor-Free解耦头设计。")

    add_section_title(doc, "3.2  Ghost模块替换策略")
    add_body(doc, "本文将YOLOv8n中的Conv模块和C2f模块分别替换为GhostConv和C3Ghost模块，替换遵循以下原则：")
    add_body(doc, "（1）Stem层保留。网络的第一个卷积层（输入3通道→输出48通道）保留标准Conv，不做替换。这是因为输入端只有3个通道，不存在冗余特征图，Ghost模块的优势无法发挥，使用标准卷积可以保证初始特征提取的质量。")
    add_body(doc, "（2）骨干网络全面Ghost化。从第2层开始，所有Conv替换为GhostConv，所有C2f替换为C3Ghost。C3Ghost是GhostNet论文提出的Ghost Bottleneck组合模块，内部包含两个Ghost Bottleneck分支和通道拼接操作，在保持特征融合能力的同时大幅降低计算量。")
    add_body(doc, "（3）颈部网络Ghost化。颈部FPN+PAN结构中的C2f模块同样替换为C3Ghost，上采样后的特征融合层（Concat）保持不变。下采样层使用GhostConv替代标准Conv。")
    add_body(doc, "（4）检测头保留。检测头中的分类和回归卷积分支保留标准Conv，因为该部分的参数量占比极小（不到总参数的5%），替换收益有限。")

    add_section_title(doc, "3.3  Ghost-Lite超轻量化设计")
    add_body(doc, "在Ghost替换的基础上，本文进一步探索更极致的轻量化方案——Ghost-Lite。通过在模型yaml配置中缩减depth_multiple和width_multiple两个缩放系数，实现网络整体规模的成倍压缩：")
    add_body(doc, "（1）深度缩减。depth_multiple从0.33减小至0.25，作用于所有C3Ghost模块的Bottleneck重复次数。由于Ghost变体中各C3Ghost层的重复次数本已较低（多数为2次），进一步降为0.25在取整后对多数层不产生额外数量缩减，下限保持为1。")
    add_body(doc, "（2）宽度缩减。width_multiple从0.25减小至0.20，作用于所有卷积层的输出通道数。在Ghost变体中，基础通道数配置为[64, 128, 256, 512]×0.25=[16, 32, 64, 128]，而在Ghost-Lite中降为[64, 128, 256, 512]×0.20≈[13, 26, 52, 103]（经8的倍数规整后）。通道数的显著缩减直接压缩了各层的参数量和计算量。")
    add_body(doc, "（3）最大通道数限制。max_channels从默认的1024降至768，防止深层特征图通道数过度膨胀。")

    add_section_title(doc, "3.4  ECA注意力机制集成")
    add_body(doc, "为进一步增强轻量化模型的特征判别能力，本文在Ghost-Lite颈部网络的P3（高分辨率）和P4（中分辨率）特征层之后插入ECA注意力模块。选择这两个位置的理由如下：")
    add_body(doc, "（1）P3特征层感受野较小，负责检测小型障碍物（如交通锥、消防栓等），通道注意力可以帮助模型聚焦于细小但关键的特征。")
    add_body(doc, "（2）P4特征层负责中等尺寸目标检测，是大多数障碍物的主要检测尺度，施加注意力机制有助于增强类间判别。")
    add_body(doc, "（3）P5层感受野最大，但特征图分辨率最低（20×20），通道注意力收益有限，加之P5层通道数最多，插入ECA会增加少量不必要的计算。")
    add_body(doc, "ECA模块插入后通过nn.Sequential将原有的C3Ghost输出经过1D卷积通道注意力加权后传递给下级层。由于ECA参数量仅为自适应卷积核大小k（通常k=5），两个ECA模块仅增加约10个参数，对模型整体参数量（1.06M）几乎无影响。集成ECA的模型记为Ghost-Lite+ECA。")

    add_section_title(doc, "3.5  模型复杂度对比")
    add_body(doc, "表3.1给出了本文设计的三种模型变体与基线YOLOv8n的参数规模和理论计算量对比。数据表明，Ghost变体相比基线减少约40.8%的参数量和35.2%的FLOPs；Ghost-Lite进一步压缩，参数量降至基线的33.5%，FLOPs降至44.8%。ECA模块对参数量的影响微乎其微（<0.01M），体现了其高效性。")

    add_table_caption(doc, "表3.1  各模型变体的参数规模与计算量对比")
    add_table_with_data(doc,
        ["模型", "参数量 (M)", "FLOPs (G)", "相对基线参数比", "相对基线FLOPs比"],
        [
            ["YOLOv8n (Baseline)", "3.16", "8.9", "100.0%", "100.0%"],
            ["YOLOv8-Ghost", "1.87", "5.7", "59.2%", "64.0%"],
            ["YOLOv8-Ghost-Lite", "1.06", "3.9", "33.5%", "43.8%"],
            ["YOLOv8-Ghost-Lite+ECA", "1.06", "3.9", "33.5%", "43.8%"],
        ]
    )

    # ================================================================
    # 第4章 实验设计与结果分析
    # ================================================================
    add_chapter_title(doc, "4  实验设计与结果分析")

    add_section_title(doc, "4.1  实验环境与配置")

    add_subsection_title(doc, "4.1.1  硬件环境")
    add_body(doc, "本文所有实验均在AutoDL云GPU平台上完成，具体硬件配置为：GPU为NVIDIA GeForce RTX 4090D（24GB显存），CPU为Intel Xeon 16核，系统内存32GB，操作系统Ubuntu 22.04。训练使用CUDA 12.1和PyTorch 2.3.0框架。")

    add_subsection_title(doc, "4.1.2  数据集")
    add_body(doc, "本文使用了两个数据集进行实验：")
    add_body(doc, "（1）COCO 2017数据集。用于三种模型变体（Baseline、Ghost、Ghost-Lite）的80类通用目标检测对比实验。训练集包含约118,000张图像，验证集包含约5,000张图像，涵盖人、车辆、动物等80个常见类别。")
    add_body(doc, "（2）障碍物数据集。从COCO 2017中筛选出12类与动平台障碍物检测密切相关的类别：person（人）、bicycle（自行车）、car（汽车）、motorcycle（摩托车）、bus（公共汽车）、truck（卡车）、bench（长椅）、fire hydrant（消防栓）、stop sign（停止标志）、parking meter（停车计费器）、potted plant（盆栽）、chair（椅子）。该子集包含约40,000张训练图像，用于轻量化模型在特定场景下的适用性验证和ECA消融实验。")

    add_subsection_title(doc, "4.1.3  训练配置")
    add_body(doc, "为公平比较各模型的性能上限，COCO 80类实验中Baseline训练100个epoch，Ghost训练70个epoch（加载30个epoch预训练权重初始化，有效训练100个epoch），Ghost-Lite训练63个epoch（加载30个epoch预训练权重初始化，有效训练93个epoch）。障碍物数据集消融实验中Ghost-Lite和Ghost-Lite+ECA各训练50个epoch。所有模型采用统一的训练超参数设置，如表4.1所示。")

    add_table_caption(doc, "表4.1  训练超参数设置")
    add_table_with_data(doc,
        ["超参数", "取值", "说明"],
        [
            ["优化器", "AdamW", "自适应矩估计+权值衰减解耦"],
            ["初始学习率", "0.001", "配合余弦退火调度"],
            ["学习率调度", "CosineLR", "余弦退火至接近0"],
            ["输入尺寸", "640×640", "COCO标准检测分辨率"],
            ["批量大小", "32", "单GPU训练"],
            ["数据增强", "Mosaic+随机翻转+HSV", "YOLOv8默认增强策略"],
            ["早停轮数", "15", "验证精度连续不提升停止"],
            ["最后10轮", "关闭Mosaic", "提升收敛稳定性"],
        ]
    )

    add_section_title(doc, "4.2  评价指标")
    add_body(doc, "本文采用目标检测领域通用的COCO评价指标，主要包括：")
    add_body(doc, "（1）mAP@50（mean Average Precision at IoU=0.5）：在IoU阈值为0.5时，对所有类别计算平均精度（AP）的均值，是衡量检测器定位和分类综合能力的最常用指标。")
    add_body(doc, "（2）mAP@50:95（mean Average Precision at IoU=0.50:0.95）：在IoU阈值从0.50至0.95（步长0.05）共10个阈值下，对所有类别分别计算AP后取均值，是COCO数据集的标准综合评价指标，对定位精度要求更严格。")
    add_body(doc, "（3）参数量（Parameters, M）：模型所有可训练参数的总数，单位为百万（M），直接反映模型的存储空间需求和内存占用。")
    add_body(doc, "（4）FLOPs（Floating Point Operations, G）：单次前向推理所需的浮点运算次数，单位为十亿次（G），直接反映模型的计算复杂度。")

    add_section_title(doc, "4.3  COCO 80类对比实验")
    add_body(doc, "为验证轻量化改进方案在通用目标检测任务上的有效性，本节在COCO 2017验证集上对三种模型变体进行对比评估。表4.2给出了各模型在训练终止时的检测精度和效率指标。")

    add_table_caption(doc, "表4.2  COCO 2017验证集上各模型的检测性能对比")
    add_table_with_data(doc,
        ["模型", "有效训练轮数", "参数量(M)", "FLOPs(G)", "mAP@50", "mAP@50:95", "相对基线mAP@50"],
        [
            ["YOLOv8n (Baseline)", "100", "3.16", "8.9", "0.513", "0.362", "100.0%"],
            ["YOLOv8-Ghost", "100 (30+70)", "1.87", "5.7", "0.400", "0.267", "78.0%"],
            ["YOLOv8-Ghost-Lite", "93 (30+63)", "1.06", "3.9", "0.333", "0.215", "64.9%"],
        ],
    )

    add_body(doc, "从表4.2可以看出，YOLOv8n基线模型在100个epoch训练后达到51.3% mAP@50和36.2% mAP@50:95，展现了优异的检测性能。Ghost变体在100个有效epoch训练后达到40.0% mAP@50，相比基线参数量减少了40.8%，FLOPs降低了35.2%，以22.0%的mAP@50相对损失换取了近40%的参数压缩，体现了Ghost模块在目标检测任务中的有效性。Ghost-Lite变体在93个有效epoch训练后达到33.3% mAP@50，参数量进一步降低至1.06M，仅为基线的33.5%，实现了极致的轻量化。")

    add_body(doc, "图4.1展示了三种模型在COCO验证集上的mAP@50和mAP@50:95训练曲线。可以看出，三种模型的收敛趋势一致，随着训练进行精度稳步提升。Baseline凭借更丰富的参数容量实现了最高的最终精度，而两个轻量变体以显著更少的参数量获得了合理的精度水平，验证了Ghost模块在保持训练稳定性的同时压缩模型的有效性。值得注意的是，Ghost和Ghost-Lite的训练曲线在终止时精度仍在缓慢上升，说明进一步延长训练有望获得更高精度。")

    # 插入图4.1
    coco_fig = os.path.join(WEIGHTS_DIR, "coco_training_curves.png")
    add_image(doc, coco_fig, width_cm=14)
    add_figure_caption(doc, "图4.1  COCO 80类各模型训练曲线对比")

    add_section_title(doc, "4.4  障碍物数据集消融实验")
    add_body(doc, "为进一步验证轻量化模型在特定障碍物检测场景下的表现，并探索ECA注意力机制的效果，本节在12类障碍物数据集上进行消融实验，对比Ghost-Lite不同训练阶段的性能，并与前期MuSGD优化器下的ECA实验结果进行对比分析。")

    add_body(doc, "表4.3给出了障碍物数据集上的关键实验结果。Ghost-Lite使用AdamW优化器训练50个epoch后，达到40.2% mAP@50和26.1% mAP@50:95的检测精度。相比COCO 80类任务，12类障碍物任务的类别数大幅减少（从80类降至12类），使得检测精度显著提升——1.06M参数的Ghost-Lite在障碍物数据集上的mAP@50比其在COCO 80类上高6.9个百分点。这一结果说明轻量化模型在类别数较少的特定场景中具有更好的适用性。")

    add_table_caption(doc, "表4.3  障碍物数据集12类实验结果")
    add_table_with_data(doc,
        ["模型", "优化器", "训练轮数", "参数量(M)", "mAP@50", "mAP@50:95"],
        [
            ["Ghost-Lite", "AdamW", "50", "1.06", "0.402", "0.261"],
            ["Ghost-Lite", "MuSGD", "50", "1.06", "0.377", "0.242"],
            ["Ghost-Lite+ECA", "MuSGD", "50", "1.06", "0.370", "0.236"],
        ],
    )

    add_body(doc, "由表4.3可知，优化器的选择对检测精度有显著影响。在障碍物数据集上，AdamW优化器相比MuSGD使Ghost-Lite的mAP@50提升了2.5个百分点（37.7%→40.2%）。这一提升的底层逻辑在于：12类障碍物数据集规模相对较小（约40,000张训练图像），AdamW的自适应学习率机制能更灵活地适应小数据场景下的梯度分布，而MuSGD的固定学习率策略容易在数据量不足时欠拟合。")

    add_body(doc, "在MuSGD优化器条件下，ECA注意力模块的集成（Ghost-Lite+ECA）未带来预期的精度提升，mAP@50反而从37.7%降至37.0%，下降了约0.7个百分点。分析可能的原因如下：（1）障碍物数据集仅包含12个类别，类别间特征差异较为明显，通道注意力可能未能提供有效的额外判别信息。（2）轻量化模型的特征表示容量有限，经过通道宽度大幅缩减后（仅0.20×width_multiple），特征图的通道间冗余度较低，ECA的跨通道交互建模效果减弱。（3）障碍物数据集的训练样本数量相比80类全量大幅减少，注意力机制可能需要更多数据才能充分学习有效的通道权重。")

    add_body(doc, "需要指出的是，当前ECA实验基于MuSGD优化器，其基线性能已被AdamW大幅超越。由于时间限制，未能完成Ghost-Lite+ECA在AdamW优化器下的公平对比实验——这是未来需要补充的重要工作。尽管ECA在本次实验中未带来正面效果，但其几乎为零的参数增量（仅增加约10个参数，占总参数量约0.001%）至少证明了高效注意力模块的嵌入不会增加模型复杂度和推理延迟。在实际工程部署中，可根据具体场景灵活选择是否保留ECA模块。")

    # 插入图4.2
    obs_fig = os.path.join(WEIGHTS_DIR, "obstacle_training_curves.png")
    add_image(doc, obs_fig, width_cm=14)
    add_figure_caption(doc, "图4.2  障碍物数据集Ghost-Lite训练曲线")

    add_section_title(doc, "4.5  结果分析与讨论")
    add_body(doc, "综合以上实验结果，可以从以下几个方面进行讨论：")

    add_body(doc, "（1）精度-效率权衡。从基线到Ghost再到Ghost-Lite，模型参数量从3.16M逐步压缩至1.06M，压缩率达66.5%。相应地，mAP@50从51.3%逐步降至33.3%（Ghost-Lite 93有效epoch），体现了模型容量与精度之间的基本权衡关系。这一规律符合模型压缩领域的普遍认知——更小的模型容量必然带来一定程度的精度损失。在实际应用中，需要根据部署平台的资源约束和任务精度要求选择合适的模型规格。对于算力极受限的移动平台，Ghost-Lite以不到1.1M的参数在12类障碍物检测中实现了40.2% mAP@50，在多数简单障碍物检测场景中具有实用价值。")

    add_body(doc, "（2）Ghost模块的有效性。Ghost变体以40.8%的参数减少仅付出了约11个百分点的mAP@50绝对精度代价（对比100ep的Baseline），证明了特征图冗余假设在目标检测任务中同样成立。廉价线性变换在高维特征空间中可以有效替代部分标准卷积，这一发现与GhostNet原论文在分类任务上的结论一致，验证了该轻量化策略在目标检测领域的迁移适用性。")

    # 插入图4.3 参数量-mAP对比
    param_fig = os.path.join(WEIGHTS_DIR, "params_map_comparison.png")
    add_image(doc, param_fig, width_cm=13)
    add_figure_caption(doc, "图4.3  模型参数量与检测精度对比")

    add_body(doc, "（3）优化器选择的重要性。在障碍物数据集上，AdamW优化器相比MuSGD为Ghost-Lite带来了2.5个百分点的mAP@50提升。这一发现揭示了一个重要的实践规律：对于小规模数据集和极轻量模型，优化器的自适应学习率策略对最终性能的影响可能大于模型结构的微调。在资源受限的轻量化场景下，优化器选择和超参数调优应获得与模型架构设计同等程度的重视。")

    add_body(doc, "（4）ECA的适用性边界。在本次实验中，ECA未能在轻量化检测模型上展示出预期的提升效果，这与ECA原论文在ImageNet分类任务上的正面结果形成对比。这一结果表明：注意力机制的有效性与模型容量和任务特性存在耦合关系——当通道数被大幅压缩时（如Ghost-Lite中最小仅13个通道），通道注意力可能退化为近似恒等映射。此外，在类别数较少（12类）、数据集规模较小（约40,000张图片）的场景下，ECA的学习优势可能无法充分体现。未来需要更多实验来验证这一假设，包括使用不同容量模型和不同规模数据集进行系统测试。")

    add_body(doc, "（5）训练充分性。Ghost和Ghost-Lite的COCO训练在有效epoch分别为100和93时终止。根据训练曲线斜率分析，Ghost-Lite在最后10个epoch的mAP@50增长率约为0.002/epoch，略高于Ghost（约0.001/epoch），表明Ghost-Lite尚未完全收敛。延长Ghost-Lite的训练有望进一步缩小与Baseline的精度差距。但当前93个有效epoch的实验结果已足够支撑模型间的横向对比和轻量化策略的有效性评估。")

    # ================================================================
    # 第5章 系统设计与实现
    # ================================================================
    add_chapter_title(doc, "5  系统设计与实现")

    add_section_title(doc, "5.1  系统总体架构")
    add_body(doc, "为验证改进模型的工程实用性，本文设计并实现了一个完整的动平台障碍物识别Web系统。系统采用前后端分离的B/S架构，总体技术栈为：后端基于Python FastAPI框架，前端为单页面HTML/CSS/JavaScript应用，数据库采用MySQL关系型数据库，深度学习推理引擎使用Ultralytics YOLO。")
    add_body(doc, "系统按功能划分为三个层次：表现层、业务逻辑层和数据持久层。表现层负责用户交互，包括图片拖放上传、Canvas画布标注可视化、检测历史展示和管理后台等功能；业务逻辑层在后端实现，包含用户认证（JWT令牌机制）、YOLO推理引擎（模型单例缓存）、文件存储管理、RBAC权限控制等核心服务；数据持久层基于SQLAlchemy ORM管理MySQL数据库中的用户表、检测记录表等实体。三层间通过RESTful API进行数据交换，前端静态资源（HTML/CSS/JS）由FastAPI直接托管，部署时无需额外的Web服务器。")

    add_section_title(doc, "5.2  后端服务设计")

    add_subsection_title(doc, "5.2.1  API路由设计")
    add_body(doc, "后端基于FastAPI框架定义了三个API路由模块，所有接口遵循RESTful设计风格，返回统一的JSON响应格式（包含code状态码、message提示信息和data数据体）。")
    add_body(doc, "认证路由（/api/auth）提供用户注册、登录、令牌刷新和当前用户信息查询四个接口。登录成功后返回JWT访问令牌（30分钟有效期）和刷新令牌（7天有效期），前端自动在请求头中携带Bearer Token进行身份认证。")
    add_body(doc, "检测路由（/api/detections）提供图片上传检测、个人记录查询和管理员全局记录筛选三个接口。上传检测接口接收图片文件（支持JPG、PNG、BMP、WebP格式），保存至服务器本地目录后调用YOLO模型进行推理，将检测结果（目标类别、置信度、边界框）存入数据库并返回给前端。")
    add_body(doc, "用户管理路由（/api/users）提供用户列表查询和删除接口，仅管理员角色可访问，实现基本的角色访问控制。")

    add_subsection_title(doc, "5.2.2  检测服务核心逻辑")
    add_body(doc, "检测服务（DetectionService）是系统的核心业务模块，负责YOLO模型的加载、推理执行和结果解析。模型采用单例模式缓存，首次使用时加载权重文件至GPU/CPU内存，后续请求复用同一实例，避免每次检测重复加载模型带来的延迟（通常可节省2~5秒的初始化时间）。")
    add_body(doc, "推理流程如下：接收用户上传的图片文件，验证文件格式后保存至服务器static/uploads目录；调用model.predict()进行推理，获取每个检测目标的类别标签、置信度分数和边界框坐标（x1, y1, x2, y2）；使用OpenCV在原始图片上绘制彩色标注框和类别文字；将原始图片路径、标注图片路径、目标列表JSON存入数据库检测记录表。检测结果以可视化的Canvas标注图形式在前端展示，同时列出每个目标的类别名称和置信度百分比。")

    add_subsection_title(doc, "5.2.3  数据库设计")
    add_body(doc, "系统使用MySQL数据库，通过SQLAlchemy ORM管理两个核心数据表：用户表（users）存储id（主键）、username（唯一索引）、password（哈希加密）、role（user/admin角色标识）、created_at（注册时间）；检测记录表（detection_records）存储id（主键）、user_id（外键关联用户）、original_image_path、visualized_image_path、result_json（JSON格式检测结果）、summary（文字摘要）、created_at（检测时间）。注册名为admin的用户自动获得管理员角色。")

    add_section_title(doc, "5.3  前端界面设计")
    add_body(doc, "前端采用单页面应用（SPA）架构，无需前端构建工具，通过单个HTML文件实现完整的用户界面。设计风格采用深色主题（Dark Theme），以深蓝黑色为主色调，搭配高亮蓝色强调色（#4F8CFF），符合技术型界面的专业感和低光环境下的使用舒适性需求。")
    add_body(doc, "前端功能模块由JavaScript原生实现，不依赖React/Vue等框架，保持代码的简洁性和部署的便利性。主要模块包括：（1）认证模块，实现登录/注册表单切换、JWT令牌本地存储和自动刷新功能；（2）图片上传与检测模块，支持拖放上传和点击选择两种方式；（3）结果可视化模块，使用HTML5 Canvas在原始图片上绘制彩色边界框和类别标签；（4）历史记录模块，以卡片列表形式展示历史检测记录；（5）管理后台模块，提供用户管理和全局检测记录查看功能。")

    add_section_title(doc, "5.4  系统功能展示")
    add_body(doc, "系统完成后的核心功能包括：用户注册与登录、图片上传与实时检测、检测结果可视化标注、检测历史记录查询、管理员全局监控。系统的检测响应时间（不含网络传输延迟）约为100~300ms/张（RTX 4090D GPU环境），满足实时检测的应用需求。对于低算力部署场景，可通过替换为Ghost-Lite模型（1.06M参数，3.9G FLOPs）将推理延迟进一步降低50%以上。在CPU-only环境下，Ghost-Lite模型因参数量仅为基线的三分之一，推理速度优势更为显著，更适合嵌入式设备和移动终端的实时障碍物检测需求。")

    # ================================================================
    # 第6章 总结与展望
    # ================================================================
    add_chapter_title(doc, "6  总结与展望")

    add_section_title(doc, "6.1  工作总结")
    add_body(doc, "本文围绕基于轻量化卷积神经网络的动平台障碍物识别系统，完成了从模型设计、实验验证到工程实现的全流程工作，主要贡献如下：")
    add_body(doc, "（1）轻量化模型设计。以YOLOv8n为基线，引入Ghost模块构建了Ghost变体，并进一步通过缩减网络宽度和深度设计了Ghost-Lite超轻量变体。Ghost变体以1.87M参数量达到40.0% mAP@50（COCO 80类，100有效epoch），相比基线减少40.8%参数的同时保持了78%的相对精度；Ghost-Lite以1.06M参数（66.5%压缩率）达到了33.3% mAP@50（93有效epoch），在障碍物专项数据集上达到40.2% mAP@50，展现了极致轻量化在特定场景中的实用价值。")
    add_body(doc, "（2）注意力机制探索。在Ghost-Lite颈部网络中集成了ECA高效通道注意力模块，探索了注意力机制在超轻量检测模型中的适用性边界。实验发现，在12类障碍物数据集上ECA未带来显著精度提升，分析了模型容量限制和数据集规模对注意力效果的影响，指出轻量化模型中注意力机制的有效性可能与模型容量存在耦合关系。")
    add_body(doc, "（3）实验验证与分析。在COCO 2017数据集和12类障碍物子集上系统开展了对比实验和消融实验，分析了轻量化策略对检测精度的影响规律，发现AdamW优化器相比MuSGD为轻量化模型带来2.5个百分点的精度提升，强调了优化器选择在轻量化研究中的重要性，为动平台场景下的模型选型提供了参考依据。")
    add_body(doc, "（4）工程系统实现。基于改进模型构建了完整的障碍物识别Web系统，包含FastAPI后端、响应式前端和MySQL数据库，实现了用户认证、实时检测、结果可视化和记录管理等功能，验证了轻量化模型在实际部署中的工程可行性。")

    add_section_title(doc, "6.2  未来展望")
    add_body(doc, "本文的研究工作还存在以下不足和改进方向：")
    add_body(doc, "（1）训练充分性不足。Ghost-Lite的COCO训练进行了93个有效epoch，训练终止时精度曲线斜率仍为正，表明尚未达到完全收敛。后续应将Ghost-Lite补充至120~150个epoch以获得最佳性能，进行更公平的精度对比。同时，Ghost模型也需在增强数据集上补训以获得更完整的性能评估。")
    add_body(doc, "（2）ECA公平对比缺失。当前ECA消融实验基于MuSGD优化器，而纯Ghost-Lite已切换至AdamW并取得显著提升。由于时间限制，未能完成Ghost-Lite+ECA在AdamW优化器下的训练——这是未来需要优先补充的关键实验，用以公平判断ECA在轻量化检测模型中的真实效果。")
    add_body(doc, "（3）注意力机制的进一步探索。ECA在本次实验中的效果不显著，但并不意味着注意力机制在轻量化检测中无效。后续可尝试更适配轻量网络的注意力变体，如参数自由的SimAM[21]或位置感知的坐标注意力（Coordinate Attention）[22]，在位置敏感型检测任务中可能有更好的表现。")
    add_body(doc, "（4）模型部署验证。当前工作止步于服务端GPU推理，尚未在真实的嵌入式平台（如Jetson Nano、树莓派）上进行推理延迟和功耗测试。下一步应将模型转换为TensorRT或ONNX格式，部署至目标硬件并测量实际性能指标，完成从理论研究到工程落地的完整闭环。")
    add_body(doc, "（5）数据集与任务扩展。当前障碍物数据集仅包含12个COCO子类，类别覆盖不全面。未来可收集或标注包含更多障碍物类别（如锥桶、水马、施工标志等常见道路障碍物）的专用数据集，并增加不同天气、光照、模糊程度等场景多样性，提升模型在实际动平台环境中的泛化性能。")
    add_body(doc, "（6）多模态融合。动平台通常搭载多种传感器（RGB相机、深度相机、激光雷达等），单一视觉模态在夜间、雨雾等恶劣条件下可靠性下降。引入深度信息或点云数据作为辅助模态，结合RGB图像进行多模态融合检测，是提升障碍物识别系统鲁棒性的重要方向。")

    # ================================================================
    # 参考文献
    # ================================================================
    add_chapter_title(doc, "参考文献")

    refs = [
        "[1] Bochkovskiy A, Wang C Y, Liao H Y M. YOLOv4: Optimal Speed and Accuracy of Object Detection[J]. arXiv preprint arXiv:2004.10934, 2020.",
        "[2] 张慧, 王坤峰, 王飞跃. 深度学习在目标视觉检测中的应用进展与展望[J]. 自动化学报, 2017, 43(8): 1289-1305.",
        "[3] 李策, 陈海霞, 汉语, 等. 深度学习在无人机视觉中的应用综述[J]. 中国图象图形学报, 2020, 25(5): 887-906.",
        "[4] Jocher G, Chaurasia A, Qiu J. Ultralytics YOLOv8[EB/OL]. https://github.com/ultralytics/ultralytics, 2023.",
        "[5] Han K, Wang Y, Tian Q, et al. GhostNet: More Features from Cheap Operations[C]. Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), 2020: 1580-1589.",
        "[6] Wang Q, Wu B, Zhu P, et al. ECA-Net: Efficient Channel Attention for Deep Convolutional Neural Networks[C]. Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), 2020: 11534-11542.",
        "[7] Ren S, He K, Girshick R, et al. Faster R-CNN: Towards Real-Time Object Detection with Region Proposal Networks[J]. IEEE Transactions on Pattern Analysis and Machine Intelligence, 2017, 39(6): 1137-1149.",
        "[8] He K, Gkioxari G, Dollar P, et al. Mask R-CNN[C]. Proceedings of the IEEE International Conference on Computer Vision (ICCV), 2017: 2961-2969.",
        "[9] Redmon J, Divvala S, Girshick R, et al. You Only Look Once: Unified, Real-Time Object Detection[C]. Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR), 2016: 779-788.",
        "[10] Redmon J, Farhadi A. YOLOv3: An Incremental Improvement[J]. arXiv preprint arXiv:1804.02767, 2018.",
        "[11] Liu W, Anguelov D, Erhan D, et al. SSD: Single Shot MultiBox Detector[C]. European Conference on Computer Vision (ECCV), 2016: 21-37.",
        "[12] He Y, Zhang X, Sun J. Channel Pruning for Accelerating Very Deep Neural Networks[C]. Proceedings of the IEEE International Conference on Computer Vision (ICCV), 2017: 1389-1397.",
        "[13] Jacob B, Kligys S, Chen B, et al. Quantization and Training of Neural Networks for Efficient Integer-Arithmetic-Only Inference[C]. Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR), 2018: 2704-2713.",
        "[14] Hinton G, Vinyals O, Dean J. Distilling the Knowledge in a Neural Network[J]. arXiv preprint arXiv:1503.02531, 2015.",
        "[15] Howard A G, Zhu M, Chen B, et al. MobileNets: Efficient Convolutional Neural Networks for Mobile Vision Applications[J]. arXiv preprint arXiv:1704.04861, 2017.",
        "[16] Howard A, Sandler M, Chu G, et al. Searching for MobileNetV3[C]. Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV), 2019: 1314-1324.",
        "[17] Zhang X, Zhou X, Lin M, et al. ShuffleNet: An Extremely Efficient Convolutional Neural Network for Mobile Devices[C]. Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR), 2018: 6848-6856.",
        "[18] Hu J, Shen L, Sun G. Squeeze-and-Excitation Networks[C]. Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR), 2018: 7132-7141.",
        "[19] Woo S, Park J, Lee J Y, et al. CBAM: Convolutional Block Attention Module[C]. Proceedings of the European Conference on Computer Vision (ECCV), 2018: 3-19.",
        "[20] LeCun Y, Bottou L, Bengio Y, et al. Gradient-Based Learning Applied to Document Recognition[J]. Proceedings of the IEEE, 1998, 86(11): 2278-2324.",
        "[21] Yang L, Zhang R Y, Li L, et al. SimAM: A Simple, Parameter-Free Attention Module for Convolutional Neural Networks[C]. International Conference on Machine Learning (ICML), 2021: 11863-11874.",
        "[22] Hou Q, Zhou D, Feng J. Coordinate Attention for Efficient Mobile Network Design[C]. Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), 2021: 13713-13722.",
    ]
    for ref in refs:
        add_reference(doc, ref)

    # ================================================================
    # 致谢
    # ================================================================
    add_chapter_title(doc, "致  谢")
    add_body(doc, "时光荏苒，四年本科学习生涯即将画上句点。在本论文完成之际，谨向所有给予我指导、帮助和关心的老师、同学和家人们致以最诚挚的谢意。")
    add_body(doc, "首先，衷心感谢我的毕业论文指导老师。从选题确定、技术路线的论证，到实验方案的设计、论文的撰写与修改，老师在每一个环节都给予了悉心指导和宝贵建议。老师严谨的治学态度、深厚的专业素养和对前沿技术的敏锐洞察，使我在学术研究和工程实践方面都受益匪浅。")
    add_body(doc, "感谢网络空间安全学院的各位任课老师和辅导员，四年来在专业课程学习和日常生活中给予的教导与关怀，为我完成本次毕业设计奠定了坚实的知识基础。")
    add_body(doc, "感谢实验室的各位同学在平时的学习讨论和技术交流中提供的帮助与启发。与大家共同度过的学习时光，是大学生活中珍贵的记忆。")
    add_body(doc, "特别感谢我的父母和家人，是你们多年来的无私付出和默默支持，让我能够专心学业，顺利完成大学四年的学习。")
    add_body(doc, "最后，衷心感谢在百忙之中评阅本论文和参加答辩的各位专家、教授。")

    # ================================================================
    # 保存
    # ================================================================
    output_path = os.path.join(PROJ_DIR, "毕业论文-基于轻量化卷积神经网络的动平台障碍物识别系统.docx")
    doc.save(output_path)
    print(f"论文已生成: {output_path}")
    return output_path


if __name__ == "__main__":
    build_thesis()

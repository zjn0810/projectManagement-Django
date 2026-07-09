from django.shortcuts import render


def placeholder_url(slug):
    return f"/portfolio/detail/{slug}/"


def index(request):
    profile = {
        "name": "zhangjiannan",
        "role": "NVIDIA AI Cluster Delivery Engineer",
        "tagline": "专注 GPU 集群部署、网络联调、系统交付、性能验收与运维移交。",
        "location": "中国",
        "email": "2443464529@qq.com",
    }

    metrics = [
        {"value": "100+", "label": "GPU 服务器交付经验", "note": "可替换为真实累计数量"},
        {"value": "8", "label": "核心交付阶段", "note": "上架、布线、装机、联调、测试、验收"},
        {"value": "24h", "label": "现场问题响应", "note": "面向交付闭环的排障节奏"},
        {"value": "L0-L3", "label": "问题定位覆盖", "note": "硬件、系统、网络、集群软件"},
    ]

    capability_groups = [
        {
            "title": "GPU 服务器与系统",
            "items": [
                {"label": "NVIDIA GPU", "url": placeholder_url("nvidia-gpu"), "description": "GPU 型号识别、健康检查、固件与驱动适配。"},
                {"label": "NVLink / NVSwitch", "url": placeholder_url("nvlink-nvswitch"), "description": "GPU 互联拓扑检查与 Fabric Manager 联调。"},
                {"label": "BMC / BIOS", "url": placeholder_url("bmc-bios"), "description": "带外管理、启动项、性能相关 BIOS 参数检查。"},
                {"label": "RAID", "url": placeholder_url("raid"), "description": "系统盘与数据盘阵列配置、状态检查与故障定位。"},
                {"label": "Linux", "url": placeholder_url("linux"), "description": "操作系统安装、内核参数、基础服务和批量配置。"},
                {"label": "PXE 批量部署", "url": placeholder_url("pxe-deploy"), "description": "批量装机流程、模板维护与交付效率提升。"},
            ],
        },
        {
            "title": "驱动与计算栈",
            "items": [
                {"label": "NVIDIA Driver", "url": placeholder_url("nvidia-driver"), "description": "驱动安装、版本匹配、nvidia-smi 状态检查。"},
                {"label": "CUDA", "url": placeholder_url("cuda"), "description": "CUDA Toolkit 版本规划、样例验证与环境变量配置。"},
                {"label": "Fabric Manager", "url": placeholder_url("fabric-manager"), "description": "NVSwitch 服务器 Fabric Manager 服务部署与异常排查。"},
                {"label": "NVIDIA Container Toolkit", "url": placeholder_url("container-toolkit"), "description": "容器 GPU 透传、Docker / Kubernetes 运行时配置。"},
                {"label": "DCGM", "url": placeholder_url("dcgm"), "description": "GPU 监控、诊断、健康检查和指标采集。"},
                {"label": "GPU Burn", "url": placeholder_url("gpu-burn"), "description": "GPU 压力测试、温度功耗观察和稳定性验证。"},
            ],
        },
        {
            "title": "集群网络",
            "items": [
                {"label": "InfiniBand", "url": placeholder_url("infiniband"), "description": "IB HCA、Subnet Manager、链路速率和拓扑检查。"},
                {"label": "RoCE", "url": placeholder_url("roce"), "description": "PFC / ECN、MTU、RDMA 连通性与丢包排查。"},
                {"label": "交换机联调", "url": placeholder_url("switch-tuning"), "description": "端口规划、VLAN、链路聚合和高速网络联调。"},
                {"label": "链路健康检查", "url": placeholder_url("link-health"), "description": "端口状态、误码、速率、线缆和模块检查。"},
                {"label": "iperf", "url": placeholder_url("iperf"), "description": "TCP / UDP 网络吞吐基线测试。"},
                {"label": "NCCL Tests", "url": placeholder_url("nccl-tests"), "description": "多机多卡通信性能验收和瓶颈定位。"},
            ],
        },
        {
            "title": "调度与平台",
            "items": [
                {"label": "Slurm", "url": placeholder_url("slurm"), "description": "GPU 作业调度、节点分区、队列与资源验证。"},
                {"label": "Kubernetes", "url": placeholder_url("kubernetes"), "description": "GPU Operator、节点标签、设备插件与容器调度。"},
                {"label": "Docker", "url": placeholder_url("docker"), "description": "基础运行环境、镜像验证和 GPU 容器运行测试。"},
                {"label": "镜像仓库", "url": placeholder_url("image-registry"), "description": "离线镜像、私有仓库和交付环境镜像管理。"},
                {"label": "用户环境", "url": placeholder_url("user-environment"), "description": "账号、权限、模块环境和训练框架基础验证。"},
                {"label": "运维移交", "url": placeholder_url("handover"), "description": "交付报告、故障清单、巡检手册与客户培训。"},
            ],
        },
    ]

    project_cases = [
        {
            "title": "某智算中心 GPU 集群交付",
            "url": placeholder_url("case-ai-datacenter-delivery"),
            "scale": "数十台 GPU 服务器，IB / RoCE 高速网络",
            "role": "负责系统部署、驱动安装、网络联调、NCCL 性能测试与验收文档。",
            "result": "完成交付验收，沉淀部署记录、故障清单和运维移交材料。",
        },
        {
            "title": "AI 训练集群性能验收",
            "url": placeholder_url("case-ai-training-acceptance"),
            "scale": "多节点多卡训练环境",
            "role": "围绕 GPU、网络、存储、系统版本进行一致性检查与性能基线测试。",
            "result": "定位性能波动原因，形成可复用的验收测试流程。",
        },
        {
            "title": "GPU 节点故障排查与恢复",
            "url": placeholder_url("case-gpu-node-troubleshooting"),
            "scale": "生产前交付现场",
            "role": "处理 GPU 掉卡、驱动异常、链路不稳定、版本兼容等问题。",
            "result": "缩短问题闭环时间，保障集群按计划进入验收阶段。",
        },
    ]

    delivery_steps = [
        "需求确认",
        "硬件上架",
        "网络布线",
        "系统装机",
        "驱动部署",
        "集群联调",
        "性能验收",
        "文档移交",
    ]

    articles = [
        {
            "title": "NVIDIA GPU 集群交付流程拆解",
            "url": placeholder_url("article-gpu-cluster-delivery"),
            "summary": "从需求确认、设备上架、系统部署到验收移交的完整流程。",
        },
        {
            "title": "NCCL Tests 如何判断集群通信性能",
            "url": placeholder_url("article-nccl-tests"),
            "summary": "用 all_reduce、bus bandwidth 等指标判断多机多卡通信质量。",
        },
        {
            "title": "InfiniBand / RoCE 交付常见问题清单",
            "url": placeholder_url("article-rdma-network-issues"),
            "summary": "围绕链路、MTU、PFC、Subnet Manager、误码等问题建立排查路径。",
        },
        {
            "title": "GPU 驱动、CUDA、Fabric Manager 版本匹配经验",
            "url": placeholder_url("article-version-matrix"),
            "summary": "记录驱动、CUDA、Fabric Manager、容器运行时之间的版本约束。",
        },
    ]

    return render(
        request,
        "portfolio/index.html",
        {
            "profile": profile,
            "metrics": metrics,
            "capability_groups": capability_groups,
            "project_cases": project_cases,
            "delivery_steps": delivery_steps,
            "articles": articles,
        },
    )


def detail(request, slug):
    title = slug.replace("-", " ").title()
    detail_info = {
        "slug": slug,
        "title": title,
        "category": "预留内容页",
        "summary": "这里是默认跳转页。后期可以把能力项、项目案例或技术文章改成独立详情内容。",
        "sections": [
            "当前页面已经完成路由预留，可以从首页的能力标签、项目案例和技术文章进入。",
            "后续可以在这里补充项目背景、实施范围、关键步骤、故障处理、测试结果和交付文档。",
            "如果内容变多，可以继续升级为数据库模型或 Markdown 文件管理。",
        ],
    }
    return render(request, "portfolio/detail.html", {"detail": detail_info})

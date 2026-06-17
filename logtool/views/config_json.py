import json
from django.shortcuts import render
from django.contrib import messages


def parse_hardware_json(request):
    context = {}

    if request.method == "POST" and request.FILES.get("json_file"):
        uploaded_file = request.FILES["json_file"]

        if not uploaded_file.name.endswith('.json'):
            messages.error(request, "请上传一个后缀为 .json 的文件！")
            return render(request, "config_json/config_json.html", context)

        try:
            file_data = uploaded_file.read().decode('utf-8')
            data = json.loads(file_data)

            # --- 1. 基础系统与光纤网卡分流 ---
            system = data.get("system", {})
            raid = data.get("raid", {})
            mellanox_devices = data.get("mellanox", {}).get("devices", [])
            cx6_devices = [d for d in mellanox_devices if "CX6" in d.get("series", "")]
            cx7_devices = [d for d in mellanox_devices if "CX7" in d.get("series", "")]

            # --- 2. 新增：业务网卡（Business NICs）解析 ---
            business_devices = data.get("business_nics", {}).get("devices", [])

            # --- 3. 磁盘分流与过滤（仅支持 SMART） ---
            all_disks = data.get("disks", {}).get("devices", [])
            sata_disks = []
            nvme_disks = []
            for d in all_disks:
                if d.get("smart_supported") is True:
                    bytes_val = d.get("capacity_bytes", 0)
                    disk_info = {
                        "device": d.get("device"),
                        "type": d.get("type"),
                        "model": d.get("model"),
                        "capacity_gb": round(bytes_val / (1024 ** 3), 2) if bytes_val else "N/A",
                        "serial": d.get("serial", "N/A")
                    }
                    if d.get("type") == "NVMe":
                        nvme_disks.append(disk_info)
                    else:
                        sata_disks.append(disk_info)

            # --- 4. 内存与 GPU 提取 ---
            memory_modules = data.get("memory", {}).get("modules", [])
            gpu_devices = data.get("gpu", {}).get("devices", [])
            cpu_sockets = data.get("cpu", {}).get("sockets", [])

            # --- 5. 序列号 SN 精细化提取（加入业务网卡 SN） ---
            memory_sns = [m['sn'] for m in memory_modules if m.get('sn')]
            gpu_sns = [g['serial'] for g in gpu_devices if g.get('serial')]
            cx6_sns = [n['serial'] for n in cx6_devices if n.get('serial')]
            cx7_sns = [n['serial'] for n in cx7_devices if n.get('serial')]
            sata_sns = [d['serial'] for d in sata_disks if d.get('serial') and d['serial'] != 'N/A']
            nvme_sns = [d['serial'] for d in nvme_disks if d.get('serial') and d['serial'] != 'N/A']

            # 过滤掉 Unknown/LOM 这种无效的业务网卡SN，如果有真实SN则保留
            biz_sns = [b['serial'] for b in business_devices if b.get('serial') and "Unknown" not in b.get('serial')]

            sn_copy_strings = {
                "memory": " ".join(memory_sns),
                "gpu": " ".join(gpu_sns),
                "cx6": " ".join(cx6_sns),
                "cx7": " ".join(cx7_sns),
                "sata": " ".join(sata_sns),
                "nvme": " ".join(nvme_sns),
                "biz": " ".join(biz_sns) if biz_sns else "暂无有效SN(板载LOM)"
            }

            # --- 6. 整合上下文 ---
            context = {
                "parsed": True,
                "system": system,
                "raid": raid,
                "metrics": {
                    "total_cores": data.get("cpu", {}).get("total_cores", 0),
                    "total_gb": data.get("memory", {}).get("total_gb", 0),
                    "gpu_count": len(gpu_devices),
                    "cx6_count": len(cx6_devices),
                    "cx7_count": len(cx7_devices),
                    "sata_count": len(sata_disks),
                    "nvme_count": len(nvme_disks),
                    "biz_count": len(business_devices)  # 业务网卡数量
                },
                "details": {
                    "cpu_model": cpu_sockets[0].get("model", "N/A") if cpu_sockets else "N/A",
                    "gpu_model": gpu_devices[0].get("name", "N/A") if gpu_devices else "N/A",
                    "gpu_mem_mb": gpu_devices[0].get("memory_mb", 0) if gpu_devices else 0,
                },
                "memory_modules": memory_modules,
                "sata_disks": sata_disks,
                "nvme_disks": nvme_disks,
                "cx6_devices": cx6_devices,
                "cx7_devices": cx7_devices,
                "gpu_devices": gpu_devices,  # 确保这一行在
                "business_devices": business_devices,  # 传入前端
                "sn_strings": sn_copy_strings
            }
            messages.success(request, "资产解析成功！已同步补齐板载业务网卡数据。")

        except json.JSONDecodeError:
            messages.error(request, "解析失败，请检查 JSON 格式。")
        except Exception as e:
            messages.error(request, f"未知错误: {str(e)}")

    return render(request, "config_json/config_json.html", context)

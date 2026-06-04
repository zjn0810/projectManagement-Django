document.addEventListener("DOMContentLoaded", function () {

    const snInput = document.getElementById("server_sn");
    const snList = document.getElementById("sn-list");
    const vendorInput = document.getElementById("server_vendor");

    if (!snInput || !snList || !vendorInput) return;

    snInput.addEventListener("input", function () {

        const keyword = this.value;

        if (!keyword) {
            snList.innerHTML = "";
            return;
        }

        fetch(`/repair/sn/search/?keyword=${keyword}`)
            .then(res => res.json())
            .then(data => {

                snList.innerHTML = "";

                if (data.length === 0) {
                    snList.innerHTML = "<div style='padding:10px;color:#64748b'>无匹配SN</div>";
                    return;
                }

                data.forEach(item => {

                    const div = document.createElement("div");

                    div.innerHTML = `
                        <span style="font-weight:500">${item.sn}</span>
                        <span style="float:right;color:#64748b;font-size:12px">
                            ${item.supplier}
                        </span>
                    `;

                    div.onclick = function () {
                        snInput.value = item.sn;
                        vendorInput.value = item.supplier;
                        snList.innerHTML = "";
                    };

                    snList.appendChild(div);
                });
            })
            .catch(err => {
                console.error("SN搜索失败:", err);
            });
    });

    // 点击外部关闭下拉
    document.addEventListener("click", function (e) {
        if (!e.target.closest(".sn-box")) {
            snList.innerHTML = "";
        }
    });

});

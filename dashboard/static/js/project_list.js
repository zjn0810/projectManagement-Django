let deleteUrl = "";

/**
 * 打开弹窗
 */
function openDeleteModal(id, name) {

    const modal = document.getElementById("deleteModal");

    deleteUrl = "/project/delete/" + id + "/";

    document.getElementById("deleteProjectName").innerText = name;
    document.getElementById("confirmDeleteBtn").href = deleteUrl;

    modal.classList.add("show");
}

/**
 * 关闭弹窗
 */
function closeDeleteModal() {

    const modal = document.getElementById("deleteModal");

    modal.classList.remove("show");
}

/**
 * ESC关闭
 */
document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
        closeDeleteModal();
    }
});

/**
 * 点击遮罩关闭
 */
window.addEventListener("DOMContentLoaded", function () {

    const modal = document.getElementById("deleteModal");

    modal.addEventListener("click", function (e) {
        if (e.target === modal) {
            closeDeleteModal();
        }
    });
});

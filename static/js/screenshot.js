document.addEventListener('DOMContentLoaded', function() {
    const screenshotBtn = document.getElementById('screenshot-btn');
    const screenshotArea = document.getElementById('screenshot-area');

    screenshotBtn.addEventListener('click', function() {
        if (screenshotArea) {
            window.scrollTo(0, 0); // 确保页面滚动到顶部
            html2canvas(screenshotArea, {
                scale: 2, // 提高分辨率
                useCORS: true,
                logging: true, // 打开日志记录以调试
                onrendered: function(canvas) {
                    // 截图成功时的处理代码
                    const imgData = canvas.toDataURL('image/png');
                    const downloadLink = document.createElement('a');
                    downloadLink.href = imgData;
                    downloadLink.download = '选号助手.png';
                    downloadLink.style.display = 'none';
                    document.body.appendChild(downloadLink);
                    downloadLink.click();
                    document.body.removeChild(downloadLink);
                }
            }).then(function(canvas) {
                // 在这里处理 canvas
                const imgData = canvas.toDataURL('image/png');
                const downloadLink = document.createElement('a');
                downloadLink.href = imgData;
                downloadLink.download = '截图.png';
                downloadLink.style.display = 'none';
                document.body.appendChild(downloadLink);
                downloadLink.click();
                document.body.removeChild(downloadLink);
            }).catch(function(error) {
                console.error('截图失败:', error);
            });
        } else {
            console.error('未找到截图区域（screenshotArea）');
        }
    });
});

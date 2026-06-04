let originalCombinations = ''; // 用于保存原始的组合数据

document.addEventListener('DOMContentLoaded', (event) => {
    const outputText = document.getElementById('output-text');
    originalCombinations = outputText.value.trim(); // 保存原始的组合数据

    const shaHaoCheckboxes = document.querySelectorAll('input[name="sha_hao"]');
    const dingDanCheckboxes = document.querySelectorAll('input[name="ding_dan"]');
    const shaHeZhiCheckboxes = document.querySelectorAll('input[name="sha_he_zhi"]');
    const dingHeZhiCheckboxes = document.querySelectorAll('input[name="ding_he_zhi"]');
    const wanWeiShaHaoCheckboxes = document.querySelectorAll('input[name="wan_wei_sha_hao"]');
    const qianWeiShaHaoCheckboxes = document.querySelectorAll('input[name="qian_wei_sha_hao"]');
    const baiWeiShaHaoCheckboxes = document.querySelectorAll('input[name="bai_wei_sha_hao"]');
    const shiWeiShaHaoCheckboxes = document.querySelectorAll('input[name="shi_wei_sha_hao"]');
    const geWeiShaHaoCheckboxes = document.querySelectorAll('input[name="ge_wei_sha_hao"]');
    const wanWeiDingDanCheckboxes = document.querySelectorAll('input[name="wan_wei_ding_dan"]');
    const qianWeiDingDanCheckboxes = document.querySelectorAll('input[name="qian_wei_ding_dan"]');
    const baiWeiDingDanCheckboxes = document.querySelectorAll('input[name="bai_wei_ding_dan"]');
    const shiWeiDingDanCheckboxes = document.querySelectorAll('input[name="shi_wei_ding_dan"]');
    const geWeiDingDanCheckboxes = document.querySelectorAll('input[name="ge_wei_ding_dan"]');
    const shaKuaduCheckboxes = document.querySelectorAll('input[name="sha_kuadu"]');
    const dingKuaduCheckboxes = document.querySelectorAll('input[name="ding_kuadu"]');
    const shaXingtai= document.querySelectorAll('input[name="sha_xingtai"]');

    const csrfToken = document.getElementsByName('csrfmiddlewaretoken')[0].value; // 获取CSRF token

    // 添加事件监听器
    shaHaoCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    dingDanCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    shaHeZhiCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    dingHeZhiCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    wanWeiShaHaoCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    qianWeiShaHaoCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    baiWeiShaHaoCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    shiWeiShaHaoCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    geWeiShaHaoCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    wanWeiDingDanCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    qianWeiDingDanCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    baiWeiDingDanCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    shiWeiDingDanCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    geWeiDingDanCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    shaKuaduCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    dingKuaduCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    shaXingtai.forEach(checkbox => checkbox.addEventListener('change', updateOutput));

    function resetCheckboxes() {
        const checkboxes = document.querySelectorAll('input[type="checkbox"]');
        checkboxes.forEach(cb => cb.checked = false);
        outputText.value = originalCombinations; // 将文本框内容恢复为原始的组合数据
        updateCombinationCount(); // 更新组合数量显示
    }

    function updateCombinationCount() {
        const outputTextValue = document.getElementById('output-text').value.trim();
        const combinations = outputTextValue ? outputTextValue.split(',').filter(Boolean) : [];
        const combinationCount = combinations.length;
        document.getElementById('combination-count').textContent = `组合数量: ${combinationCount}`;
    }

    function updateOutput() {
        const shaHaoValues = Array.from(document.querySelectorAll('input[name="sha_hao"]')).filter(cb => cb.checked).map(cb => cb.value);
        const dingDanValues = Array.from(document.querySelectorAll('input[name="ding_dan"]')).filter(cb => cb.checked).map(cb => cb.value);
        const shaHeZhiValues = Array.from(document.querySelectorAll('input[name="sha_he_zhi"]')).filter(cb => cb.checked).map(cb => cb.value);
        const dingHeZhiValues = Array.from(document.querySelectorAll('input[name="ding_he_zhi"]')).filter(cb => cb.checked).map(cb => cb.value);
        const wanWeiShaHaoValues = Array.from(document.querySelectorAll('input[name="wan_wei_sha_hao"]')).filter(cb => cb.checked).map(cb => cb.value);
        const qianWeiShaHaoValues = Array.from(document.querySelectorAll('input[name="qian_wei_sha_hao"]')).filter(cb => cb.checked).map(cb => cb.value);
        const baiWeiShaHaoValues = Array.from(document.querySelectorAll('input[name="bai_wei_sha_hao"]')).filter(cb => cb.checked).map(cb => cb.value);
        const shiWeiShaHaoValues = Array.from(document.querySelectorAll('input[name="shi_wei_sha_hao"]')).filter(cb => cb.checked).map(cb => cb.value);
        const geWeiShaHaoValues = Array.from(document.querySelectorAll('input[name="ge_wei_sha_hao"]')).filter(cb => cb.checked).map(cb => cb.value);
        const wanWeiDingDanValues = Array.from(document.querySelectorAll('input[name="wan_wei_ding_dan"]')).filter(cb => cb.checked).map(cb => cb.value);
        const qianWeiDingDanValues = Array.from(document.querySelectorAll('input[name="qian_wei_ding_dan"]')).filter(cb => cb.checked).map(cb => cb.value);
        const baiWeiDingDanValues = Array.from(document.querySelectorAll('input[name="bai_wei_ding_dan"]')).filter(cb => cb.checked).map(cb => cb.value);
        const shiWeiDingDanValues = Array.from(document.querySelectorAll('input[name="shi_wei_ding_dan"]')).filter(cb => cb.checked).map(cb => cb.value);
        const geWeiDingDanValues = Array.from(document.querySelectorAll('input[name="ge_wei_ding_dan"]')).filter(cb => cb.checked).map(cb => cb.value);
        const shaKuaduValues = Array.from(document.querySelectorAll('input[name="sha_kuadu"]')).filter(cb => cb.checked).map(cb => cb.value);
        const dingKuaduValues = Array.from(document.querySelectorAll('input[name="ding_kuadu"]')).filter(cb => cb.checked).map(cb => cb.value);
        const shaXingtai = Array.from(document.querySelectorAll('input[name="sha_xingtai"]')).filter(cb => cb.checked).map(cb => cb.value);

        const formData = new FormData();
        shaHaoValues.forEach(value => formData.append('sha_hao', value));
        dingDanValues.forEach(value => formData.append('ding_dan', value));
        shaHeZhiValues.forEach(value => formData.append('sha_he_zhi', value));
        dingHeZhiValues.forEach(value => formData.append('ding_he_zhi', value));
        wanWeiShaHaoValues.forEach(value => formData.append('wan_wei_sha_hao', value));
        qianWeiShaHaoValues.forEach(value => formData.append('qian_wei_sha_hao', value));
        baiWeiShaHaoValues.forEach(value => formData.append('bai_wei_sha_hao', value));
        shiWeiShaHaoValues.forEach(value => formData.append('shi_wei_sha_hao', value));
        geWeiShaHaoValues.forEach(value => formData.append('ge_wei_sha_hao', value));
        wanWeiDingDanValues.forEach(value => formData.append('wan_wei_ding_dan', value));
        qianWeiDingDanValues.forEach(value => formData.append('qian_wei_ding_dan', value));
        baiWeiDingDanValues.forEach(value => formData.append('bai_wei_ding_dan', value));
        shiWeiDingDanValues.forEach(value => formData.append('shi_wei_ding_dan', value));
        geWeiDingDanValues.forEach(value => formData.append('ge_wei_ding_dan', value));
        shaKuaduValues.forEach(value => formData.append('sha_kuadu', value));
        dingKuaduValues.forEach(value => formData.append('ding_kuadu', value));
        shaXingtai.forEach(value => formData.append('sha_xingtai', value));



        formData.append('csrfmiddlewaretoken', csrfToken); // 添加CSRF token到表单数据中

        fetch('', {
            method: 'POST',
            body: formData,
        })
        .then(response => response.text())
        .then(data => {
            const parser = new DOMParser();
            const htmlDoc = parser.parseFromString(data, 'text/html');
            const textareaContent = htmlDoc.querySelector('#output-text').value;
            outputText.value = textareaContent;
            updateCombinationCount(); // 更新组合数量显示
        });
    }

    document.getElementById('reset-btn').addEventListener('click', resetCheckboxes);
});

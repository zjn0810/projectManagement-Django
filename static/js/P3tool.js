let originalCombinations = ''; // 用于保存原始的组合数据

document.addEventListener('DOMContentLoaded', (event) => {
    const outputText = document.getElementById('output-text');
    originalCombinations = outputText.value.trim(); // 保存原始的组合数据

    const shaHaoCheckboxes = document.querySelectorAll('input[name="sha_hao"]');
    const dingDanCheckboxes = document.querySelectorAll('input[name="ding_dan"]');
    const dingDan2Checkboxes = document.querySelectorAll('input[name="ding_dan_2"]');
    const dingDan3Checkboxes = document.querySelectorAll('input[name="ding_dan_3"]');
    const dingDan4Checkboxes = document.querySelectorAll('input[name="ding_dan_4"]');
    const dingDan5Checkboxes = document.querySelectorAll('input[name="ding_dan_5"]');
    const dingDan6Checkboxes = document.querySelectorAll('input[name="ding_dan_6"]');
    const dingDanYuCheckboxes = document.querySelectorAll('input[name="ding_dan_yu"]');
    const shaHeZhiCheckboxes = document.querySelectorAll('input[name="sha_he_zhi"]');
    const dingHeZhiCheckboxes = document.querySelectorAll('input[name="ding_he_zhi"]');
    const baiWeiShaHaoCheckboxes = document.querySelectorAll('input[name="bai_wei_sha_hao"]');
    const shiWeiShaHaoCheckboxes = document.querySelectorAll('input[name="shi_wei_sha_hao"]');
    const geWeiShaHaoCheckboxes = document.querySelectorAll('input[name="ge_wei_sha_hao"]');
    const baiWeiDingDanCheckboxes = document.querySelectorAll('input[name="bai_wei_ding_dan"]');
    const shiWeiDingDanCheckboxes = document.querySelectorAll('input[name="shi_wei_ding_dan"]');
    const geWeiDingDanCheckboxes = document.querySelectorAll('input[name="ge_wei_ding_dan"]');
    const shaKuaduCheckboxes = document.querySelectorAll('input[name="sha_kuadu"]');
    const dingKuaduCheckboxes = document.querySelectorAll('input[name="ding_kuadu"]');
    const shaFrequencyCheckboxes = document.querySelectorAll('input[name="sha_frequence"]');
    const shaTolastgapCheckboxes = document.querySelectorAll('input[name="sha_tolastissue"]');
    const dingZuCheckboxes = document.querySelectorAll('input[name="ding_zu"]');

    const csrfToken = document.getElementsByName('csrfmiddlewaretoken')[0].value; // 获取CSRF token

    // 添加事件监听器
    shaHaoCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    dingDanCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    dingDan2Checkboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    dingDan3Checkboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    dingDan4Checkboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    dingDan5Checkboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    dingDan6Checkboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    dingDanYuCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    shaHeZhiCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    dingHeZhiCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    baiWeiShaHaoCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    shiWeiShaHaoCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    geWeiShaHaoCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    baiWeiDingDanCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    shiWeiDingDanCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    geWeiDingDanCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    shaKuaduCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    dingKuaduCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    shaFrequencyCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    shaTolastgapCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));
    dingZuCheckboxes.forEach(checkbox => checkbox.addEventListener('change', updateOutput));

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
        const dingDan2Values = Array.from(document.querySelectorAll('input[name="ding_dan_2"]')).filter(cb => cb.checked).map(cb => cb.value);
        const dingDan3Values = Array.from(document.querySelectorAll('input[name="ding_dan_3"]')).filter(cb => cb.checked).map(cb => cb.value);
        const dingDan4Values = Array.from(document.querySelectorAll('input[name="ding_dan_4"]')).filter(cb => cb.checked).map(cb => cb.value);
        const dingDan5Values = Array.from(document.querySelectorAll('input[name="ding_dan_5"]')).filter(cb => cb.checked).map(cb => cb.value);
        const dingDan6Values = Array.from(document.querySelectorAll('input[name="ding_dan_6"]')).filter(cb => cb.checked).map(cb => cb.value);
        const dingDanYuValues = Array.from(document.querySelectorAll('input[name="ding_dan_yu"]')).filter(cb => cb.checked).map(cb => cb.value);
        const shaHeZhiValues = Array.from(document.querySelectorAll('input[name="sha_he_zhi"]')).filter(cb => cb.checked).map(cb => cb.value);
        const dingHeZhiValues = Array.from(document.querySelectorAll('input[name="ding_he_zhi"]')).filter(cb => cb.checked).map(cb => cb.value);
        const baiWeiShaHaoValues = Array.from(document.querySelectorAll('input[name="bai_wei_sha_hao"]')).filter(cb => cb.checked).map(cb => cb.value);
        const shiWeiShaHaoValues = Array.from(document.querySelectorAll('input[name="shi_wei_sha_hao"]')).filter(cb => cb.checked).map(cb => cb.value);
        const geWeiShaHaoValues = Array.from(document.querySelectorAll('input[name="ge_wei_sha_hao"]')).filter(cb => cb.checked).map(cb => cb.value);
        const baiWeiDingDanValues = Array.from(document.querySelectorAll('input[name="bai_wei_ding_dan"]')).filter(cb => cb.checked).map(cb => cb.value);
        const shiWeiDingDanValues = Array.from(document.querySelectorAll('input[name="shi_wei_ding_dan"]')).filter(cb => cb.checked).map(cb => cb.value);
        const geWeiDingDanValues = Array.from(document.querySelectorAll('input[name="ge_wei_ding_dan"]')).filter(cb => cb.checked).map(cb => cb.value);
        const shaKuaduValues = Array.from(document.querySelectorAll('input[name="sha_kuadu"]')).filter(cb => cb.checked).map(cb => cb.value);
        const dingKuaduValues = Array.from(document.querySelectorAll('input[name="ding_kuadu"]')).filter(cb => cb.checked).map(cb => cb.value);
        const shaFrequencyValues = Array.from(document.querySelectorAll('input[name="sha_frequence"]')).filter(cb => cb.checked).map(cb => cb.value);
        const shaTolastissueValues = Array.from(document.querySelectorAll('input[name="sha_tolastissue"]')).filter(cb => cb.checked).map(cb => cb.value);
        const dingZuValues = Array.from(document.querySelectorAll('input[name="ding_zu"]')).filter(cb => cb.checked).map(cb => cb.value);

        const formData = new FormData();
        shaHaoValues.forEach(value => formData.append('sha_hao', value));
        dingDanValues.forEach(value => formData.append('ding_dan', value));
        dingDan2Values.forEach(value => formData.append('ding_dan_2', value));
        dingDan3Values.forEach(value => formData.append('ding_dan_3', value));
        dingDan4Values.forEach(value => formData.append('ding_dan_4', value));
        dingDan5Values.forEach(value => formData.append('ding_dan_5', value));
        dingDan6Values.forEach(value => formData.append('ding_dan_6', value));
        dingDanYuValues.forEach(value => formData.append('ding_dan_yu', value));
        shaHeZhiValues.forEach(value => formData.append('sha_he_zhi', value));
        dingHeZhiValues.forEach(value => formData.append('ding_he_zhi', value));
        baiWeiShaHaoValues.forEach(value => formData.append('bai_wei_sha_hao', value));
        shiWeiShaHaoValues.forEach(value => formData.append('shi_wei_sha_hao', value));
        geWeiShaHaoValues.forEach(value => formData.append('ge_wei_sha_hao', value));
        baiWeiDingDanValues.forEach(value => formData.append('bai_wei_ding_dan', value));
        shiWeiDingDanValues.forEach(value => formData.append('shi_wei_ding_dan', value));
        geWeiDingDanValues.forEach(value => formData.append('ge_wei_ding_dan', value));
        shaKuaduValues.forEach(value => formData.append('sha_kuadu', value));
        dingKuaduValues.forEach(value => formData.append('ding_kuadu', value));
        shaFrequencyValues.forEach(value => formData.append('sha_frequence', value));
        shaTolastissueValues.forEach(value => formData.append('sha_tolastissue', value));
        dingZuValues.forEach(value => formData.append('ding_zu', value));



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

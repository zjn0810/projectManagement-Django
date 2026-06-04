$(document).ready(function () {
    // 点击事件：开始计算
    $('.btn-calculate').click(function () {
        // 收集选中的数据
        var formData = {
            'killNumbers': collectValues('killNumbersGroup', 'number-circle', 'red'),
            'retainNumbers': collectValues('retainNumbersGroup', 'number-circle:not(.red)'),
            'killSumValues': collectValues('killSumValuesGroup', 'number-circle', 'orange'),
            'killSpans': collectValues('killSpansGroup', 'number-circle', 'red'),
            'retainSpans': collectValues('retainSpansGroup', 'number-circle:not(.red)'),
            'killOddEvenRatios': collectValues('oddEvenRatiosGroup', 'number-rectangle', 'red'),
            'retainOddEvenRatios': collectValues('retainOddEvenRatiosGroup', 'number-rectangle:not(.red)'),
            'killIntervalRatios': collectValues('killIntervalRatiosGroup', 'number-rectangle', 'red'),
            'retainIntervalRatios': collectValues('retainIntervalRatiosGroup', 'number-rectangle:not(.red)'),
            'killSpecial': collectValues('killSpecialGroup', 'number-rectangle', 'red'),
            'retainSpecial': collectValues('retainSpecialGroup', 'number-rectangle:not(.red)'),
            'randomCount': $('#randomCountSelect').val() // 添加随机选择的数量
        };

        // 发送AJAX请求到后端
        $.ajax({
            type: 'POST',
            url: '/shuangse_tool/',  // 确保此处URL正确指向你的后端处理视图
            data: formData,
            dataType: 'json',
            beforeSend: function () {
                // 在发送请求之前显示进度条
                $('#progress').show();
            },
            success: function (data) {
                // 处理成功响应
                console.log(data);
                $('#results').html('<div class="alert alert-success" role="alert">'+ data.remaining_text +'</div>');
            },
            error: function (error) {
                // 处理错误响应
                console.error('AJAX请求失败', error);
                $('#results').html('<div class="alert alert-danger" role="alert">计算失败，请稍后重试。</div>');
            },
            complete: function () {
                // 请求完成后隐藏进度条
                $('#progress').hide();
            }
        });
    });

    // 点击事件：展示所有结果
    $('.btn-show-all').click(function () {
        // 收集选中的数据
        var formData = {
            'killNumbers': collectValues('killNumbersGroup', 'number-circle', 'red'),
            'retainNumbers': collectValues('retainNumbersGroup', 'number-circle:not(.red)'),
            'killSumValues': collectValues('killSumValuesGroup', 'number-circle', 'orange'),
            'killSpans': collectValues('killSpansGroup', 'number-circle', 'red'),
            'retainSpans': collectValues('retainSpansGroup', 'number-circle:not(.red)'),
            'killOddEvenRatios': collectValues('oddEvenRatiosGroup', 'number-rectangle', 'red'),
            'retainOddEvenRatios': collectValues('retainOddEvenRatiosGroup', 'number-rectangle:not(.red)'),
            'killIntervalRatios': collectValues('killIntervalRatiosGroup', 'number-rectangle', 'red'),
            'retainIntervalRatios': collectValues('retainIntervalRatiosGroup', 'number-rectangle:not(.red)'),
            'killSpecial': collectValues('killSpecialGroup', 'number-rectangle', 'red'),
            'retainSpecial': collectValues('retainSpecialGroup', 'number-rectangle:not(.red)'),
        };

        // 发送AJAX请求到后端展示所有结果
        $.ajax({
            type: 'GET',
            url: '/shuangse_showall/',  // 根据你的实际情况调整URL
            data: formData,
            dataType: 'json',
            success: function (data) {
                // 处理成功响应
                // 处理成功响应
                console.log(data);
                if (data.message === 1000){
                     $('#random-or-all').html("<div class=\"alert alert-warning\" role=\"alert\">大于1000条数据，暂不支持展示。</div>");
                     $('#cool-display-area').empty().html(html)
                }

                else if (data.selections.length > 0) {
                    $('#random-or-all').empty().html(html)
                    var html = '<div class=text-muted" role="alert">';
                    html += '<p>筛选后的所有组合：</p>';
                    html += '<div class="d-flex flex-wrap">';
                    $.each(data.selections, function (index, number) {
                        html += '<div class="number-item">' + number + '</div>';
                    });
                    html += '</div></div>';
                    $('#cool-display-area').html(html); // 更新显示区域内容
                } else {
                    $('#random-or-all').html('<div class="alert alert-warning" role="alert">无数据</div>');
                    $('#cool-display-area').empty().html(html)
                }
            },
            error: function (error) {
                // 处理错误响应
                console.error('AJAX请求失败', error);
                $('#random-or-all').html('<div class="alert alert-danger" role="alert">请求失败，请稍后重试。</div>');
            },
            complete: function () {
                // 请求完成后隐藏进度条
                $('#progress').hide();
            }
        });
    });



    // 点击事件：随机选择
    $('.btn-random').click(function () {
        var formData = {
            'killNumbers': collectValues('killNumbersGroup', 'number-circle', 'red'),
            'retainNumbers': collectValues('retainNumbersGroup', 'number-circle:not(.red)'),
            'killSumValues': collectValues('killSumValuesGroup', 'number-circle', 'orange'),
            'killSpans': collectValues('killSpansGroup', 'number-circle', 'red'),
            'retainSpans': collectValues('retainSpansGroup', 'number-circle:not(.red)'),
            'killOddEvenRatios': collectValues('oddEvenRatiosGroup', 'number-rectangle', 'red'),
            'retainOddEvenRatios': collectValues('retainOddEvenRatiosGroup', 'number-rectangle:not(.red)'),
            'killIntervalRatios': collectValues('killIntervalRatiosGroup', 'number-rectangle', 'red'),
            'retainIntervalRatios': collectValues('retainIntervalRatiosGroup', 'number-rectangle:not(.red)'),
            'killSpecial': collectValues('killSpecialGroup', 'number-rectangle', 'red'),
            'retainSpecial': collectValues('retainSpecialGroup', 'number-rectangle:not(.red)'),
            'randomCount': $('#randomCountSelect').val(), // 添加随机选择的数量
        }
        $.ajax({
            type: 'POST',
            url: '/shuangseRandom/',  // 根据你的实际情况调整URL
            data: formData,
            dataType: 'json',
            success: function (data) {
                // 处理成功响应
                console.log(data);
                if (data.selections.length > 0) {
                    $('#random-or-all').empty().html(html)
                    var html = '<div class="text-muted" role="alert">';
                    html += '<p>随机选择的号码：</p>';
                    html += '<div class="d-flex flex-wrap">';
                    $.each(data.selections, function(index, number) {
                        html += '<div class="number-item">' + number + '</div>';
                    });
                    html += '</div></div>';

                    $('#cool-display-area').html(html); // 更新显示区域内容
                } else {
                    $('#cool-display-area').html('<div class="alert alert-warning" role="alert">无数据。</div>');
                }

            },
            error: function (error) {
                // 处理错误响应
                console.error('AJAX请求失败', error);
                $('#random-or-all').html('<div class="alert alert-danger" role="alert">随机选择失败，请稍后重试。</div>');
            },
        });
    });

    // 辅助函数：收集选中的值
    function collectValues(groupName, subGroupName, colorName) {
        var values = [];
        var selector = '#' + groupName + (subGroupName ? ' .' + subGroupName : '') + (colorName ? '.' + colorName : '') + '.checked';
        $(selector).each(function () {
            values.push($(this).data('value'));
        });
        return values;
    }

    // 点击事件：选中/取消选中
    $(document).on('click', '.number-circle, .number-rectangle', function () {
        $(this).toggleClass('checked');
        updateHiddenFields();
    });

    // 更新隐藏字段的值
    function updateHiddenFields() {
        $('#killNumbers').val(collectValues('killNumbersGroup', 'number-circle', 'red'));
        $('#retainNumbers').val(collectValues('retainNumbersGroup', 'number-circle:not(.red)'));
        $('#killSumValues').val(collectValues('killSumValuesGroup', 'number-circle', 'orange'));
        $('#killSpans').val(collectValues('killSpansGroup', 'number-circle', 'red'));
        $('#retainSpans').val(collectValues('retainSpansGroup', 'number-circle:not(.red)'));
        $('#killOddEvenRatios').val(collectValues('oddEvenRatiosGroup', 'number-rectangle', 'red'));
        $('#retainOddEvenRatios').val(collectValues('retainOddEvenRatiosGroup', 'number-rectangle:not(.red)'));
        $('#killIntervalRatios').val(collectValues('killIntervalRatiosGroup', 'number-rectangle', 'red'));
        $('#retainIntervalRatios').val(collectValues('retainIntervalRatiosGroup', 'number-rectangle:not(.red)'));
        $('#killSpecial').val(collectValues('killSpecialGroup', 'number-rectangle', 'red'));
        $('#retainSpecial').val(collectValues('retainSpecialGroup', 'number-rectangle:not(.red)'));
    }
});

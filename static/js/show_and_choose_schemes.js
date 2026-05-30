$(document).ready(function() {
    let selectedSchemes = [];
    let selectionMode = 'multiple'; // по умолчанию

    // Определяем режим выбора по data-атрибуту контейнера
    const schemesContainer = $('#schemes-container');
    if (schemesContainer.data('selection-mode') === 'single') {
        selectionMode = 'single';
    }

    function checkAndLoadSchemes() {
        const width = $('#width').val();
        if (width) {
            $.getJSON(`/get_schemes/${width}`, function(schemes) {
                const container = $('#schemes-container');
                container.empty();

                if (schemes.length > 0) {
                    schemes.forEach(scheme => {
                        // Для radio – проверяем, выбрана ли эта схема (selectedSchemes[0] === scheme.name)
                        let isSelected = false;
                        if (selectionMode === 'single') {
                            isSelected = (selectedSchemes.length === 1 && selectedSchemes[0] === scheme.name);
                        } else {
                            isSelected = selectedSchemes.includes(scheme.name);
                        }

                        // Генерируем input в зависимости от режима
                        let inputHtml = '';
                        if (selectionMode === 'single') {
                            inputHtml = `<input type="radio" name="scheme_radio" value="${scheme.name}" ${isSelected ? 'checked' : ''}>`;
                        } else {
                            inputHtml = `<input type="checkbox" name="scheme_checkbox" value="${scheme.name}" ${isSelected ? 'checked' : ''}>`;
                        }

                        const schemeCard = `
                            <div class="scheme-card ${isSelected ? 'selected' : ''}" data-scheme-name="${scheme.name}">
                                <div class="scheme-name">${scheme.name}</div>
                                <img src="${scheme.image_url}"
                                     alt="${scheme.name}"
                                     class="scheme-img"
                                     onerror="this.style.display='none'">
                                <div class="scheme-checkbox">
                                    ${inputHtml}
                                    Выбрать
                                </div>
                            </div>
                        `;
                        container.append(schemeCard);
                    });
                    $('#schemes-section').show();
                } else {
                    $('#schemes-section').show();
                    container.html('<p>Нет подходящих схем для указанной ширины</p>');
                    selectedSchemes = []; // Сбрасываем выбранные схемы
                }

                // Обновляем скрытое поле
                $('#scheme-choices-hidden').val(selectedSchemes.join(','));
            });
        } else {
            $('#schemes-section').hide();
        }
    }

    // Проверяем при загрузке страницы
    checkAndLoadSchemes();

    // Обработчики для полей ширины и высоты
    $('#width, #height').on('blur', function() {
        checkAndLoadSchemes();
    });

    // Общая функция обновления выбранных схем (для radio и checkbox)
    function updateSelectedSchemes() {
        if (selectionMode === 'single') {
            // Находим выбранный radio
            const checkedRadio = $('input[name="scheme_radio"]:checked');
            if (checkedRadio.length) {
                const schemeName = checkedRadio.val();
                selectedSchemes = [schemeName];
                // Убираем класс selected со всех карточек, затем добавляем выбранной
                $('.scheme-card').removeClass('selected');
                $(`.scheme-card[data-scheme-name="${schemeName}"]`).addClass('selected');
            } else {
                selectedSchemes = [];
                $('.scheme-card').removeClass('selected');
            }
        } else {
            // Множественный режим: собираем все отмеченные чекбоксы
            selectedSchemes = [];
            $('input[name="scheme_checkbox"]:checked').each(function() {
                selectedSchemes.push($(this).val());
            });
            // Обновляем классы selected на карточках
            $('.scheme-card').removeClass('selected');
            selectedSchemes.forEach(name => {
                $(`.scheme-card[data-scheme-name="${name}"]`).addClass('selected');
            });
        }
        $('#scheme-choices-hidden').val(selectedSchemes.join(','));
    }

    // Обработчик клика по карточке схемы (для удобства)
    $(document).on('click', '.scheme-card', function(e) {
        // Если клик пришёлся на сам input – не обрабатываем, чтобы избежать двойного срабатывания
        if ($(e.target).is('input[type="checkbox"], input[type="radio"]')) {
            return;
        }

        const schemeName = $(this).data('scheme-name');
        const input = $(this).find('input');

        if (selectionMode === 'single') {
            // В режиме radio – просто ставим галочку на этом элементе
            input.prop('checked', true);
            updateSelectedSchemes();
        } else {
            // В режиме checkbox – переключаем состояние
            input.prop('checked', !input.prop('checked'));
            updateSelectedSchemes();
        }
    });

    // Обработчик изменения состояния input (checkbox/radio)
    $(document).on('change', '.scheme-card input', function() {
        updateSelectedSchemes();
    });

    // Обработчик отправки формы
    $('#calculation-form').on('submit', function(e) {
        // Убеждаемся, что скрытое поле обновлено
        $('#scheme-choices-hidden').val(selectedSchemes.join(','));

        if (selectedSchemes.length === 0) {
            e.preventDefault();
            alert('Пожалуйста, выберите хотя бы одну схему');
            return false;
        }
    });
});
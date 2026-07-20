from collections import Counter
from math import ceil, trunc

from sqlite import get_price, get_length, get_door_amount, get_fixed_sash_amount, get_rails_amount, get_price_color, \
    get_coverage_rate_sashes, get_coverage_rate_doors, get_sub_num, get_glass_price, get_salary, get_price_glukhar, \
    get_price_glass_glukhar_on_area

GLASS_HEIGHT_DOOR_SUB = 202
GLASS_HEIGHT_SASH_SUB = 46
GLUKHAR_GLASS_SUB = 78  # (мм) - ширина бруса, которая отнимается 2 раза (2 раза от высоты и 2 раза от ширины)
# при расчете размера стеклопакета на глухаре
WEIGHT_GLASS_CONST = 55  # 55 кг в 1 м² стеклопакета (нужно для расчета веса для определения выгрузки и разноски)

BEAM_LIST_FOR_WORK = ['1K', '2', '3K', '4K', '5K', '6K', '7K', '8K', '9C', '10K', '11K', '14C']
COEF_FURNITURE = 1.1  # коэффициент дилера для фурнтиры
# ЦЕНА ФУРНИТУРЫ
price_dict = {'Standard': 39500 * COEF_FURNITURE, 'Standard+': 53500 * COEF_FURNITURE}
length_dict = {'Standard': 2600, 'Standard+': 3000}


def mul_dict(dictionary):
    return sum([k * v for k, v in dictionary.items()])


def get_door_area(portal_width, portal_height, scheme):
    door_count = get_door_amount(scheme)
    fixed_sash_count = get_fixed_sash_amount(scheme)
    w = ceil(portal_width / (door_count + fixed_sash_count))
    return (w * portal_height) / 1_000_000


def get_perimeter(width, height):
    """Возвращает периметр в метрах"""
    return 2 * (width + height) / 1_000


def find_multiple_perimeter(perimeter, n=6):
    """Находит ближайший периметр, который кратный n м; по умолчанию n=6"""
    return ceil(perimeter / n) * n


def count_frequencies(lst):
    # Подсчитываем количество каждого элемента
    counts = Counter(lst)
    return dict(counts)


def process_list(lst):
    # Сортируем список по убыванию для оптимального объединения
    sorted_list = sorted(lst, reverse=True)
    result = []
    used = [False] * len(sorted_list)  # Отмечаем использованные элементы

    for i in range(len(sorted_list)):
        if used[i]:
            continue

        current = sorted_list[i]
        # Если текущий элемент уже 3000, просто добавляем его
        if current == 3000:
            result.append(3000)
            used[i] = True
            continue

        # Пытаемся найти комбинацию с другими элементами
        combination = [current]
        total = current
        used[i] = True

        for j in range(i + 1, len(sorted_list)):
            if not used[j] and total + sorted_list[j] <= 3000:
                total += sorted_list[j]
                combination.append(sorted_list[j])
                used[j] = True

        # Если нашли комбинацию из нескольких элементов, заменяем на 3000
        if len(combination) > 1:
            result.append(3000)
        else:
            result.append(current)

    # Сортируем результат для последовательного вывода
    return sorted(result)


def calculate_parts(total_length, part_length=3000):
    parts = []
    # Добавляем детали стандартной длины, пока возможно
    while total_length >= part_length:
        parts.append(part_length)
        total_length -= part_length
    # Добавляем оставшуюся часть, если она не нулевая
    if total_length > 0:
        parts.append(total_length)
    return parts


def count_bars(width: float, height: float, bar_length: float = 6) -> int:
    """
    Возвращает количество брусков длиной bar_length (по умолчанию 6 м),
    необходимых для покрытия периметра прямоугольника с заданными
    шириной и высотой.
    """
    perimeter = find_multiple_perimeter(2 * (width + height) / 1000)
    # Округляем вверх, так как нужно целое число брусков
    return ceil(perimeter / bar_length)


def amount_k1(portal_width, portal_height):
    amount_h = [portal_height, portal_height]  # высоты всегда две
    amount_w = [portal_width, portal_width]  # минимальное кол-во ширины, сверху и снизу
    if portal_width >= 3000:
        amount_w = calculate_parts(portal_width) * 2
    amount_w = count_frequencies(amount_w)
    amount_h = count_frequencies(amount_h)
    return amount_w, amount_h


def get_price_k1(amount_w: dict, amount_h: dict):
    amount = sum(amount_w.values()) + sum(amount_h.values())
    price = get_price('1K')
    length = get_length('1K')
    total = (amount * price * length) / 1000
    return total


def amount_2(scheme):
    return get_door_amount(scheme)


def get_price_2(scheme):
    amount = amount_2(scheme)
    price = get_price('2')
    length = get_length('1K')
    return (price * amount * length) / 1000


def get_price_3k(portal_height):
    beam_id = '3K'
    amount_h = [portal_height, portal_height]  # высоты всегда две
    price = len(amount_h) * get_price(beam_id) * get_length(beam_id) / 1000
    return price


def get_price_4k(has_rain, portal_width, scheme, do_round=True):
    beam_id = '4K'
    if not has_rain:
        return 0
    fixed_sash = get_fixed_sash_amount(scheme)
    doors = get_door_amount(scheme)
    stvorki = doors + fixed_sash

    result = (portal_width / stvorki)
    if int(result) < 3000:
        if do_round:
            result = ceil(result / 100) * 100
    price = get_price(beam_id)
    return {'w_list': result, 'price': (result * fixed_sash * price) / 1000}


def get_price_5k(has_rain, portal_width, portal_height, scheme):
    beam_id = '5K'
    fixed_sash = get_fixed_sash_amount(scheme)
    doors = get_door_amount(scheme)
    stvorki = doors + fixed_sash
    price = get_price(beam_id)
    length = get_length(beam_id)

    amount_h = [portal_height, portal_height] * fixed_sash
    half_w = ceil(portal_width / stvorki)
    price_h = (len(amount_h) * price * length) / 1000

    if not has_rain:
        amount_w = [half_w, half_w] * fixed_sash + [half_w + 55] * doors
    else:
        amount_w = [half_w] * fixed_sash + [half_w + 55] * doors

    upgrade_w = process_list(amount_w)
    price_w = (len(upgrade_w) * price * length) / 1000
    result = {'price': price_w + price_h, 'w_list': count_frequencies(amount_w),
              'h_list': count_frequencies(amount_h)}
    if has_rain:
        dict_4k = get_price_4k(has_rain, portal_width, scheme, do_round=False)
        price_4k = dict_4k['price']
        result['price'] += price_4k
    return result


def get_price_6k(has_rain, portal_width, scheme):
    if not has_rain:
        return {'price': 0, 'w_list': {0: 0}}
    beam_id = '6K'
    fixed_sash = get_fixed_sash_amount(scheme)
    doors = get_door_amount(scheme)
    stvorki = doors + fixed_sash
    price = get_price(beam_id)
    result = ceil(portal_width / stvorki) + 110
    if int(result) < 3000:
        result = ceil(result / 100) * 100

    return {'price': (result * doors * price) / 1000, 'w_list': {result: doors}}


def get_price_7k(has_rain, portal_width, portal_height, scheme):
    beam_id = '7K'

    fixed_sash = get_fixed_sash_amount(scheme)
    doors = get_door_amount(scheme)
    stvorki = doors + fixed_sash
    length = get_length(beam_id)
    w = ceil(portal_width / stvorki) + 110

    amount_h = [portal_height, portal_height] * doors
    if not has_rain:
        amount_w = [w] * doors
    else:
        amount_w = []
    price = (len(amount_h) + len(amount_w)) * get_price(beam_id) * length / 1000
    if amount_w:
        return {"price": price, 'w_list': count_frequencies(amount_w), 'h_list': count_frequencies(amount_h)}
    return {"price": price, 'h_list': count_frequencies(amount_h)}


def get_price_8k(portal_width, scheme, beam_id='8K'):
    fixed_sash = get_fixed_sash_amount(scheme)
    doors = get_door_amount(scheme)
    stvorki = doors + fixed_sash

    w = ceil(portal_width / stvorki) + 110
    if int(w) < 3000:
        w = ceil(w / 100) * 100
    amount_w = [w] * doors
    price = w * doors * get_price(beam_id) / 1000
    return {"price": price, 'w_list': count_frequencies(amount_w)}


def get_price_9c(portal_width, portal_height, scheme):
    fixed_sash = get_fixed_sash_amount(scheme)
    doors = get_door_amount(scheme)
    stvorki = doors + fixed_sash

    w = ceil(portal_width / stvorki)
    amount_h = [portal_height, portal_height] * doors
    amount_w = [w, w] * doors
    price = (len(amount_h) + len(amount_w)) * get_price('9C') * get_length('9C') / 1000
    return {"price": price, 'w_list': count_frequencies(amount_w), 'h_list': count_frequencies(amount_h)}


def get_price_11k(portal_width):
    return {'price': portal_width * get_price('11K') / 1000, 'w_list': {portal_width: 1}}


def get_price_12c(portal_width, portal_height, scheme):
    fixed_sash = get_fixed_sash_amount(scheme)
    doors = get_door_amount(scheme)
    stvorki = doors + fixed_sash
    amount_h = [portal_height, portal_height] * doors
    w = ceil(portal_width / stvorki) + 110
    amount_w = [w] * doors
    price = (len(amount_h) + len(amount_w)) * get_price('12C') * get_length('12C') / 1000
    return {"price": price, 'w_list': count_frequencies(amount_w), 'h_list': count_frequencies(amount_h)}


def get_price_13c(portal_width, scheme):
    fixed_sash = get_fixed_sash_amount(scheme)
    doors = get_door_amount(scheme)
    stvorki = doors + fixed_sash

    w = ceil(portal_width / stvorki) + 110
    amount_w = [w] * doors
    price = (len(amount_w)) * get_price('13C') * get_length('13C') / 1000
    return {"price": price, 'w_list': count_frequencies(amount_w)}


def get_price_14c(portal_height, scheme):
    doors = get_door_amount(scheme)
    amount_h = [portal_height, portal_height] * doors

    price = len(amount_h) * get_price('14C') * get_length('14C') / 1000
    return {"price": price, 'h_list': count_frequencies(amount_h)}


def get_rails_price(portal_width, scheme, rail_id):
    rails_amount = get_rails_amount(scheme)
    rails_price = portal_width * rails_amount * get_price(rail_id) / 1000
    amount_w = [portal_width] * rails_amount
    return {'price': rails_price, 'w_list': count_frequencies(amount_w)}


def calculate_hardware(scheme, hardware_type):
    doors = get_door_amount(scheme)
    price = price_dict[hardware_type] * doors
    length = length_dict[hardware_type]
    return {"price": price, 'w_list': {length: doors}}


def calculate_color(color, scheme, portal_width, portal_height):
    door_count = get_door_amount(scheme)
    fixed_sash_count = get_fixed_sash_amount(scheme)

    door_area = get_door_area(portal_width, portal_height, scheme)

    first_rate_door, second_rate_door = get_coverage_rate_doors(color)
    first_rate_sash, second_rate_sash = get_coverage_rate_sashes(color)
    first_price_color, second_price_color = get_price_color(color)

    first_color_amount = door_area * (door_count * first_rate_door + fixed_sash_count * first_rate_sash)
    first_color_amount = round(first_color_amount, 2)

    second_color_amount = door_area * (door_count * second_rate_door + fixed_sash_count * second_rate_sash)
    second_color_amount = round(second_color_amount, 2)

    first_color_price = first_price_color * first_color_amount
    first_color_price = round(first_color_price, 2)

    second_color_price = second_price_color * second_color_amount
    second_color_price = round(second_color_price, 2)

    name_dict = {"RAL": ['RAL-эмаль', 'RAL-грунт'], "Лесс": ['Лесс-лак', 'Лесс-грунт']}
    result = {name_dict[color][0]: {'price': first_color_price, 'w_list': {'-': first_color_amount}},
              name_dict[color][1]: {'price': second_color_price, 'w_list': {'-': second_color_amount}}}
    return result


def calculate_glass(scheme, glass_type, portal_width, portal_height):
    glass_door_w_sub = get_sub_num('door', scheme)  # створка
    glass_sash_w_sub = get_sub_num('sash', scheme)  # глухарь

    doors_amount = get_door_amount(scheme)
    sashes_amount = get_fixed_sash_amount(scheme)
    stvorki = doors_amount + sashes_amount

    glass_door_w = (portal_width / stvorki) - glass_door_w_sub
    glass_door_h = portal_height - GLASS_HEIGHT_DOOR_SUB

    sash_door_w = (portal_width / stvorki) - glass_sash_w_sub
    sash_door_h = portal_height - GLASS_HEIGHT_SASH_SUB

    glass_price = get_glass_price(glass_type)

    glass_door_area = glass_door_w * glass_door_h
    sash_door_area = sash_door_w * sash_door_h

    doors_price = glass_door_area * doors_amount * glass_price / 1_000_000
    sashes_price = sash_door_area * sashes_amount * glass_price / 1_000_000

    res = {'doors': {'price': doors_price, 'w_list': {glass_door_w: '-'}, 'h_list': {glass_door_h: doors_amount}},
           'sashes': {'price': sashes_price, 'w_list': {sash_door_w: '-'}, 'h_list': {sash_door_h: sashes_amount}}}
    return res


def calculate_beams(portal_width: int, portal_height: int, has_rain: bool, hardware: str,
                    color: str, glass_type: str, schemes: list):
    """
    возвращает цену за брусок и его количество
    :param color: RAL/Лесс
    :param glass_type: Тип стеклопакета
    :param hardware: Тип фурнитуры
    :param portal_height: оригинальная высота портала
    :param portal_width: оригинальная ширина портала
    :param has_rain: стоит ли портал на улице
    :param schemes: какие схемы рассчитываем
    :return: dict
    """
    workpiece = {
        scheme: {'1K': [], '2': [], '3K': [], '4K': [], '5K': [], '6K': [], '7K': [], '8K': [], '9C': [], '10K': [],
                 '11K': [], '12C': [], '13C': [], '14C': []} for scheme in schemes}
    work_data = {scheme: [] for scheme in schemes}

    for scheme in schemes:
        amount_w, amount_h = amount_k1(portal_width, portal_height)

        price_1k = get_price_k1(amount_w, amount_h)
        workpiece[scheme]['1K'] = {'price': price_1k, 'w_list': amount_w, 'h_list': amount_h}

        price_2 = get_price_2(scheme)
        workpiece[scheme]['2'] = {'price': price_2, 'h_list': {portal_height: amount_2(scheme)}}

        price_3k = get_price_3k(portal_height)
        workpiece[scheme]['3K'] = {'price': price_3k, 'h_list': {portal_height: 2}}

        if has_rain:
            dict_4k = get_price_4k(has_rain, portal_width, scheme)
            workpiece[scheme]['4K'] = {'price': dict_4k['price'],
                                       'w_list': {dict_4k['w_list']: get_fixed_sash_amount(scheme)}}
        else:
            workpiece[scheme]['4K'] = {'price': 0, 'w_list': {0: 0}}

        workpiece[scheme]['5K'] = get_price_5k(has_rain, portal_width, portal_height, scheme)
        workpiece[scheme]['6K'] = get_price_6k(has_rain, portal_width, scheme)

        workpiece[scheme]['7K'] = get_price_7k(has_rain, portal_width, portal_height, scheme)
        workpiece[scheme]['8K'] = get_price_8k(portal_width, scheme)
        workpiece[scheme]['9C'] = get_price_9c(portal_width, portal_height, scheme)
        workpiece[scheme]['10K'] = get_price_8k(portal_width, scheme, beam_id='10K')
        workpiece[scheme]['11K'] = get_price_11k(portal_width)

        workpiece[scheme]['12C'] = get_price_12c(portal_width, portal_height, scheme)
        workpiece[scheme]['13C'] = get_price_13c(portal_width, scheme)
        workpiece[scheme]['14C'] = get_price_14c(portal_height, scheme)

        workpiece[scheme]['ЮП-968'] = get_rails_price(portal_width, scheme, 'ЮП-968')
        workpiece[scheme]['ЮП-969'] = get_rails_price(portal_width, scheme, 'ЮП-969')

        workpiece[scheme]['Фурнитура'] = calculate_hardware(scheme, hardware)

        name_dict = {"RAL": ['RAL-эмаль', 'RAL-грунт'], "Лесс": ['Лесс-лак', 'Лесс-грунт']}
        data = calculate_color(color, scheme, portal_width, portal_height)
        for name in name_dict[color]:
            workpiece[scheme][name] = data[name]

        glass_data = calculate_glass(scheme, glass_type, portal_width, portal_height)
        workpiece[scheme]['Стеклопакет 40 мм створка'] = glass_data['doors']
        workpiece[scheme]['Стеклопакет 40 мм глухарь'] = glass_data['sashes']

    for scheme in schemes:
        calculated_work = calculate_work(workpiece, portal_width, portal_height)[scheme]

        work_data[scheme] = calculated_work
        work_result = summ_work(calculated_work)

        workpiece[scheme]['Работа столяр'] = {'price': work_result['столяр'], 'w_list': {'-': '-'}}
        workpiece[scheme]['Работа маляр'] = {'price': work_result['маляр'], 'w_list': {'-': '-'}}

    return workpiece, work_data


def summ_work(data):
    res = {'столяр': 0, 'маляр': 0}
    for beam in data:
        res["столяр"] += ceil(data[beam]['столяр'])
        res['маляр'] += ceil(data[beam]['маляр'])
    res["столяр"] = ceil(res["столяр"])
    res["маляр"] = ceil(res["маляр"])
    return res


def calculate_work(workpiece: dict, portal_width, portal_height):
    result = {scheme: {beam: 0
                       for beam in BEAM_LIST_FOR_WORK}
              for scheme in workpiece.keys()}
    for scheme in workpiece.keys():

        for beam in BEAM_LIST_FOR_WORK:
            data = workpiece[scheme][beam]

            price = data['price']

            has_w_list = data.get('w_list', False)
            has_h_list = data.get('h_list', False)

            if not price:
                result[scheme][beam] = {'столяр': 0, 'маляр': 0}
                continue
            try:
                beam_price_carpenter = get_salary(beam, 'carpenter')
                beam_price_painter = get_salary(beam, 'painter')
            except TypeError:
                continue

            if has_w_list and has_h_list:
                mul_w = mul_dict(has_w_list)
                mul_h = mul_dict(has_h_list)

                result[scheme][beam] = {
                    'столяр': ceil((mul_w * beam_price_carpenter + mul_h * beam_price_carpenter) / 1000),
                    'маляр': ceil((mul_w * beam_price_painter + mul_h * beam_price_painter) / 1000)}
                continue

            if has_w_list:
                if '-' in has_w_list.keys() or '-' in has_w_list.values():
                    continue
                mul_w = mul_dict(has_w_list)
                result[scheme][beam] = {'столяр': ceil(mul_w * beam_price_carpenter / 1000),
                                        'маляр': ceil(mul_w * beam_price_painter / 1000)}

            if has_h_list:
                mul_h = mul_dict(has_h_list)
                result[scheme][beam] = {'столяр': ceil(mul_h * beam_price_carpenter / 1000),
                                        'маляр': ceil(mul_h * beam_price_painter / 1000)}

        door_amount = get_door_amount(scheme)
        sachs_amount = get_fixed_sash_amount(scheme)
        stvorki = door_amount + sachs_amount

        price_lock_carpenter = get_salary('lock', 'carpenter')
        price_lock_painter = get_salary('lock', 'painter')

        price_package_carpenter = get_salary('package', 'carpenter')
        price_package_painter = get_salary('package', 'painter')

        area = get_door_area(portal_width, portal_height, scheme)
        price_door_carpenter = get_salary('door', 'carpenter')
        price_door_painter = get_salary('door', 'painter')

        result[scheme]['Створка'] = {'столяр': ceil(area * price_door_carpenter),
                                     'маляр': ceil(area * price_door_painter)}
        result[scheme]['Замок'] = {'столяр': ceil(door_amount * price_lock_carpenter),
                                   'маляр': ceil(door_amount * price_lock_painter)}
        result[scheme]['Упаковка'] = {'столяр': ceil(stvorki * price_package_carpenter),
                                      'маляр': ceil(stvorki * price_package_painter)}

    return result


def calculate_glukhar_color(color, width, height, n_amount) -> dict:
    """возвращает словарь: {"RAL-эмаль": 12, "RAL-грунт": 12}"""
    CRD_varnish, CRD_grunt = get_coverage_rate_doors(color)  # varnish - лак/эмаль для простоты
    glukhar_area = width * height / 1_000_000
    price_varnish, price_grunt = get_price_color(color)

    grunt_amount = round(CRD_grunt * glukhar_area, 2)
    varnish_amount = round(CRD_varnish * glukhar_area, 2)

    total_price_grunt = ceil(grunt_amount * price_grunt)
    total_price_varnish = ceil(varnish_amount * price_varnish)
    first_color_name = "RAL-эмаль" if color == "RAL" else "Лесс-лак"

    return {first_color_name: {"price": total_price_varnish, "length": "-", "amount": varnish_amount,
                               "N_amount": varnish_amount * n_amount, "N_price": total_price_varnish * n_amount},
            f"{color}-грунт": {"price": total_price_grunt, "length": "-", "amount": grunt_amount,
                               "N_amount": grunt_amount * n_amount, "N_price": total_price_grunt * n_amount, }}


def calculate_glukhar_glass(width, height, amount, is_not_rectangle=False):
    unloading = 0

    glukar_width = width - 2 * GLUKHAR_GLASS_SUB
    glukar_height = height - 2 * GLUKHAR_GLASS_SUB
    glass_area = glukar_width * glukar_height / 1_000_000

    if not is_not_rectangle:  # прямоугольник
        price_glass = get_price_glass_glukhar_on_area(glass_area) * glass_area
    else:
        price_glass = get_price_glass_glukhar_on_area(10) * glass_area

    weight_glass = glass_area * WEIGHT_GLASS_CONST

    if weight_glass >= 160:
        # нужна выгрузка, к total += 14_000
        unloading = 14_000

    result = {"unloading": unloading,
              "price": price_glass, "length": {"w": glukar_width, "h": glukar_height},
              "amount": 1, "N_amount": amount, "N_price": price_glass * amount}
    return result


def get_all_price(result):
    price = 0
    for beam, data in result.items():
        if beam == "N":
            continue
        if isinstance(result[beam], int):
            # выгрузка или доставка являются числом
            price += result[beam]
        else:
            # иначе имеем словарь типа: {'price': 8216, 'length': 6000, 'amount': 1, 'N_amount': 2, 'N_price': 16432}
            price += result[beam]['price']
    return price


def calculate_glukhar(glukhar_data: dict):
    """
        Словарь имеет вид:
        {   "material": 'сосна',
            "color": 'RAL',
            "glukhar1": {"width": 100.0, "height": 200.0, "amount": 2, "is_not_rectangle": False},
            "glukhar2": {"width": 150.0, "height": 250.0, "amount": 2, "is_not_rectangle": true},
            ...
        }
        """
    result = {}
    material = glukhar_data.get('material')
    color = glukhar_data.get('color')

    glukhar_data.pop('material')
    glukhar_data.pop('color')

    for glukhar in glukhar_data:
        result[glukhar] = {}

        #  параметры из полученных от пользователя данных
        width = glukhar_data[glukhar]['width']
        height = glukhar_data[glukhar]['height']
        amount = glukhar_data[glukhar]['amount']
        not_rectangle = glukhar_data[glukhar]['is_not_rectangle']

        perimeter = get_perimeter(width, height)  # периметр глухаря
        glukhar_area = width * height / 1_000_000

        bigger_perimeter = find_multiple_perimeter(perimeter)

        glukhar_price = ceil(get_price_glukhar(material) * bigger_perimeter)  # цена того, из чего изготовлен брус
        glukhar_bars_amount = count_bars(width, height)

        result[glukhar]['N'] = amount

        # брус
        result[glukhar][f'Брус ({material})'] = {"price": glukhar_price, "length": 6000, "amount": glukhar_bars_amount,
                                                 "N_amount": amount * glukhar_bars_amount,
                                                 "N_price": amount * glukhar_price}
        # краска
        glukhar_color_dict = calculate_glukhar_color(color, width, height, amount)
        # {'Лесс-лак': {'price': 14598, 'amount': 8.11}, 'Лесс-грунт': {'price': 3851, 'amount': 4.53}}
        for keys, values in glukhar_color_dict.items():
            result[glukhar][keys] = values

        # стеклопакет
        glass_info = calculate_glukhar_glass(width, height, amount, not_rectangle)
        unloading = glass_info['unloading']

        glass_info.pop('unloading')

        result[glukhar]['Стеклопакет'] = glass_info
        result[glukhar]['Выгрузка'] = unloading

        #  зарплата столяру и маляру
        carpenter_salary_for_door = get_salary("door", 'carpenter')  # door = glukhar
        painter_salary_for_door = get_salary("door", 'painter')  # door = glukhar

        # расчёт зарплаты
        carpenter_salary = ceil(glukhar_area * carpenter_salary_for_door)
        painter_salary = ceil(glukhar_area * painter_salary_for_door)
        result[glukhar]['Работа столяра'] = {"price": carpenter_salary, "length": "-", "amount": 1, "N_amount": amount,
                                             "N_price": amount * carpenter_salary, }
        result[glukhar]['Работа маляра'] = {"price": painter_salary, "length": "-", "amount": 1, "N_amount": amount,
                                            "N_price": amount * painter_salary}

        total_price = get_all_price(result[glukhar])
        result[glukhar]['ИТОГО'] = {"price": total_price, "length": "-", "amount": 1, "N_amount": amount,
                                    "N_price": amount * total_price}

    return result


if __name__ == '__main__':
    test_gd = {'material': 'сосна', 'color': 'Лесс',
               'glukhar1': {'width': 2600, 'height': 2600, 'amount': 2, 'is_not_rectangle': False},
               'glukhar2': {'width': 1200, 'height': 2600, 'amount': 1, 'is_not_rectangle': False}}
    res = calculate_glukhar(test_gd)
    print(res)

from collections import Counter
from math import ceil

from sqlite import get_price, get_length, get_door_amount, get_fixed_sash_amount, get_rails_amount, get_price_color, \
    get_coverage_rate_sashes, get_coverage_rate_doors, get_sub_num, get_glass_price, get_salary

GLASS_HEIGHT_DOOR_SUB = 202
GLASS_HEIGHT_SASH_SUB = 46
BEAM_LIST_FOR_WORK = ['1K', '2', '3K', '4K', '5K', '6K', '7K', '8K', '9C', '10K', '11K', '14C']


def mul_dict(dictionary):
    for key, value in dictionary.items():
        result = key * value
        return result


def get_door_area(portal_width, portal_height, scheme):
    door_count = get_door_amount(scheme)
    fixed_sash_count = get_fixed_sash_amount(scheme)
    w = ceil(portal_width / (door_count + fixed_sash_count))
    return (w * portal_height) / 1000000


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
    price_dict = {'Standard': 39500, 'Standard+': 53500}
    length_dict = {'Standard': 2600, 'Standard+': 3000}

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

    sash_door_w = portal_width / stvorki - glass_sash_w_sub
    sash_door_h = portal_height - GLASS_HEIGHT_SASH_SUB

    glass_price = get_glass_price(glass_type)

    glass_door_area = glass_door_w * glass_door_h
    sash_door_area = sash_door_w * sash_door_h

    doors_price = glass_door_area * glass_price / 1000000
    sashes_price = sash_door_area * glass_price / 1000000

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

                result[scheme][beam] = {'столяр': ceil((mul_w * beam_price_carpenter + mul_h * beam_price_carpenter) / 1000),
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


if __name__ == '__main__':
    workpiece = {'scheme_A': {'1K': {'price': 4356.0, 'w_list': {3000: 2}, 'h_list': {2150.0: 2}},
                              '2': {'price': 1560.0, 'h_list': {2150.0: 1}},
                              '3K': {'price': 360.0, 'h_list': {2150.0: 2}},
                              '4K': {'price': 0, 'w_list': {0: 0}},
                              '5K': {'price': 1260.0, 'w_list': {1500: 2, 1555: 1}, 'h_list': {2150.0: 2}},
                              '6K': {'price': 0, 'w_list': {0: 0}},
                              '7K': {'price': 1800.0, 'w_list': {1610: 1}, 'h_list': {2150.0: 2}},
                              '8K': {'price': 374.0, 'w_list': {1700: 1}},
                              '9C': {'price': 600.0, 'w_list': {1500: 2}, 'h_list': {2150.0: 2}},
                              '10K': {'price': 178.5, 'w_list': {1700: 1}},
                              '11K': {'price': 270.0, 'w_list': {3000.0: 1}},
                              '12C': {'price': 1560.0, 'w_list': {1610: 1}, 'h_list': {2150.0: 2}},
                              '13C': {'price': 670.0, 'w_list': {1610: 1}},
                              '14C': {'price': 600.0, 'h_list': {2150.0: 2}},
                              'ЮП-968': {'price': 789.0, 'w_list': {3000.0: 1}},
                              'ЮП-969': {'price': 1431.0, 'w_list': {3000.0: 1}},
                              'Фурнитура': {'price': 39500, 'w_list': {2600: 1}},
                              'RAL-эмаль': {'price': 7417.5, 'w_list': {'-': 6.45}},
                              'RAL-грунт': {'price': 3580.0, 'w_list': {'-': 3.58}},
                              'Стеклопакет 40 мм створка': {'price': 23685.732, 'w_list': {1351.0: '-'},
                                                            'h_list': {1948.0: 1}},
                              'Стеклопакет 40 мм глухарь': {'price': 27267.84, 'w_list': {1440.0: '-'},
                                                            'h_list': {2104.0: 1}}}}

import sqlite3
from pathlib import Path

current_dir = Path(__file__).parent

db_path = current_dir / "db" / "calculation_bd.db"

# Подключаемся к БД
connect = sqlite3.connect(db_path, check_same_thread=False)


# print("Подключение к БД успешно установлено")


def get_all_schemes():
    """ Возвращает список всех схем из таблицы"""
    with connect:
        cursor = connect.cursor()
        request = """SELECT * FROM Schemes"""
        cursor.execute(request)
        portal_data = cursor.fetchall()
        return portal_data


def get_price(beam_id=None):
    """ Возвращает список кортежей (id, price)
    beam_id: если указан, возвращает id, price одного элемента; иначе возвращает список всех кортежей
    """
    with connect:
        cursor = connect.cursor()
        if beam_id:
            beam_id = beam_id.replace("K", "К").replace('C', 'С')  # замена английской К, C на русскую
            request = f"""SELECT price FROM Beams WHERE id = ?"""
            cursor.execute(request, (beam_id,))
            portal_data = cursor.fetchone()[0]

        else:
            request = f"""SELECT id, price FROM Beams"""
            cursor.execute(request)
            portal_data = cursor.fetchall()

        return portal_data


def get_length(beam_id):
    """
    возвращает длину бруска в м
    :param beam_id:
    :return: int
    """
    with connect:
        cursor = connect.cursor()

        beam_id = beam_id.replace("K", "К").replace('C', 'С')  # замена английской К, C на русскую
        request = """SELECT length FROM Beams WHERE id = ?"""
        cursor.execute(request, (beam_id,))

        length = cursor.fetchone()[0] * 1000
        return length


def get_door_amount(scheme):
    """ Возвращает количество дверей у схемы"""
    with connect:
        cursor = connect.cursor()
        request = """SELECT door FROM Schemes WHERE name = ?"""
        cursor.execute(request, (scheme,))
        door_amount = cursor.fetchone()[0]
        return door_amount


def get_fixed_sash_amount(scheme):
    """ Возвращает количество глухарей у схемы"""
    with connect:
        cursor = connect.cursor()
        request = """SELECT fixed_sash FROM Schemes WHERE name = ?"""
        cursor.execute(request, (scheme,))
        door_amount = cursor.fetchone()[0]
        return door_amount


def get_rails_amount(scheme):
    with connect:
        cursor = connect.cursor()
        req = """SELECT rail_amount FROM Schemes WHERE name = ?"""
        cursor.execute(req, (scheme,))
        rail_amount = cursor.fetchone()[0]
        return rail_amount


def get_coverage_rate_doors(color):
    with connect:
        cursor = connect.cursor()
        end = "'RAL%'" if color == 'RAL' else "'Лесс-%'"
        req = """SELECT coverage_rate_doors FROM Color WHERE name LIKE """ + end

        cursor.execute(req)
        res = [i[0] for i in cursor.fetchall()]
        return res


def get_price_color(color):
    with connect:
        cursor = connect.cursor()
        end = "'RAL%'" if color == 'RAL' else "'Лесс-%'"
        req = """SELECT price FROM Color WHERE name LIKE """ + end

        cursor.execute(req)
        res = [i[0] for i in cursor.fetchall()]
        return res


def get_coverage_rate_sashes(color):
    with connect:
        cursor = connect.cursor()
        end = "'RAL%'" if color == 'RAL' else "'Лесс-%'"
        req = """SELECT coverage_rate_sash FROM Color WHERE name LIKE """ + end

        cursor.execute(req)
        res = [i[0] for i in cursor.fetchall()]
        return res


def get_sub_num(door_type, scheme):
    """

    :param door_type: створка/глухарь
    :param scheme: схема
    :return: int
    """
    with connect:
        cursor = connect.cursor()
        column_name = 'door_sub' if door_type == 'door' else 'sash_sub'
        req = f'''SELECT {column_name} FROM Schemes WHERE name = ?'''
        cursor.execute(req, (scheme,))
        res = cursor.fetchone()[0]
        return res


def get_glass_price(glass_type):
    with connect:
        cursor = connect.cursor()
        req = f'''SELECT price FROM Glass WHERE type = ?'''
        cursor.execute(req, (glass_type,))
        res = cursor.fetchone()[0]
        return res


def get_salary(beam, worker):
    beam = beam.replace("K", "К").replace('C', 'С')
    with connect:
        cursor = connect.cursor()
        if worker == 'carpenter':
            req = f'''SELECT carpenter FROM Work WHERE beam = ?'''
        else:
            req = f'''SELECT painter FROM Work WHERE beam = ?'''
        cursor.execute(req, (beam,))
        res = cursor.fetchone()[0]
        return res


def get_price_glukhar(wood_type):
    with connect:
        cursor = connect.cursor()
        req = f'''SELECT price FROM Glukhar WHERE wood_type = ?'''
        cursor.execute(req, (wood_type,))
        res = cursor.fetchone()[0]
        return res


def get_price_glass_glukhar_on_area(area):
    if area >= 10:
        area = 9
    with connect:
        cursor = connect.cursor()
        req = f'''SELECT price FROM Glukhar_glass WHERE ? >= min_area AND ? < max_area;'''
        cursor.execute(req, (area, area,))
        res = cursor.fetchone()[0]
        return res


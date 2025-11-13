from sqlalchemy import create_engine, text

db_connection_string = "postgresql://postgres:230897@localhost:5432/QA"

db = create_engine(db_connection_string)

# Создаём таблицу для этого домашнего задания
def prepare_students_table():
    sql = """
    CREATE TABLE IF NOT EXISTS students_hw9 (
        id SERIAL PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        age INT,
        group_name VARCHAR(50)
    );
    """
    # В SQLAlchemy 2.x всегда работаем через соединение
    with db.begin() as conn:
        conn.execute(text(sql))


# вызываем при импорте файла
prepare_students_table()


# -------- Тест на добавление --------
def test_add_student():
    insert_sql = text(
        """
        INSERT INTO students_hw9 (name, age, group_name)
        VALUES (:name, :age, :group_name)
        RETURNING id;
        """
    )

    name = "Student ADD"
    age = 20
    group_name = "QA-9"

    # вставка + коммит
    with db.begin() as conn:
        result = conn.execute(
            insert_sql,
            {"name": name, "age": age, "group_name": group_name}
        )
        new_id = result.fetchone()[0]

    # проверка
    select_sql = text("SELECT * FROM students_hw9 WHERE id = :id")
    with db.connect() as conn:
        rows = conn.execute(select_sql, {"id": new_id}).mappings().all()

    assert len(rows) == 1
    row = rows[0]
    assert row["name"] == name
    assert row["age"] == age
    assert row["group_name"] == group_name

    # чистим за собой
    delete_sql = text("DELETE FROM students_hw9 WHERE id = :id")
    with db.begin() as conn:
        conn.execute(delete_sql, {"id": new_id})


# -------- Тест на изменение --------
def test_update_student():
    insert_sql = text(
        """
        INSERT INTO students_hw9 (name, age, group_name)
        VALUES (:name, :age, :group_name)
        RETURNING id;
        """
    )

    with db.begin() as conn:
        result = conn.execute(
            insert_sql,
            {"name": "Student EDIT", "age": 21, "group_name": "QA-9"}
        )
        student_id = result.fetchone()[0]

    new_name = "Student EDITED"
    new_age = 22
    new_group = "QA-10"

    update_sql = text(
        """
        UPDATE students_hw9
        SET name = :name,
            age = :age,
            group_name = :group_name
        WHERE id = :id;
        """
    )

    with db.begin() as conn:
        conn.execute(
            update_sql,
            {
                "id": student_id,
                "name": new_name,
                "age": new_age,
                "group_name": new_group,
            },
        )

    select_sql = text("SELECT * FROM students_hw9 WHERE id = :id")
    with db.connect() as conn:
        rows = conn.execute(select_sql, {"id": student_id}).mappings().all()

    assert len(rows) == 1
    row = rows[0]
    assert row["name"] == new_name
    assert row["age"] == new_age
    assert row["group_name"] == new_group

    # чистим
    delete_sql = text("DELETE FROM students_hw9 WHERE id = :id")
    with db.begin() as conn:
        conn.execute(delete_sql, {"id": student_id})


# -------- Тест на удаление --------
def test_delete_student():
    insert_sql = text(
        """
        INSERT INTO students_hw9 (name, age, group_name)
        VALUES (:name, :age, :group_name)
        RETURNING id;
        """
    )

    with db.begin() as conn:
        result = conn.execute(
            insert_sql,
            {"name": "Student DELETE", "age": 23, "group_name": "QA-11"}
        )
        student_id = result.fetchone()[0]

    delete_sql = text("DELETE FROM students_hw9 WHERE id = :id")
    with db.begin() as conn:
        conn.execute(delete_sql, {"id": student_id})

    select_sql = text("SELECT * FROM students_hw9 WHERE id = :id")
    with db.connect() as conn:
        rows = conn.execute(select_sql, {"id": student_id}).mappings().all()

    assert len(rows) == 0

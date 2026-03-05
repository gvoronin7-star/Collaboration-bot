"""Демонстрация E2E тестирования - вывод в консоль."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from tests.e2e.user_simulator import UserSimulator, UserRole, UserAction
from tests.e2e.scenario_generator import ScenarioGenerator, ResponseValidator


def main():
    print("=" * 70)
    print("1. СИМУЛЯТОР ПОЛЬЗОВАТЕЛЕЙ")
    print("=" * 70)

    sim = UserSimulator()

    # Создаем команду
    team = sim.create_team(size=5)
    print(f"\nСоздано пользователей: {len(team)}")
    for u in team:
        print(f"  - ID: {u.user_id}, Роль: {u.role.value}, Имя: {u.username}")

    # Генерируем задачи
    print("\nСгенерированные задачи:")
    for i in range(5):
        print(f"  {i+1}. {sim.generate_task_text()}")

    # Генерируем последовательность действий
    user = team[0]
    actions = sim.generate_command_sequence(user, num_actions=4)
    print(f"\nПоследовательность действий для {user.username}:")
    for action, data in actions:
        if action == UserAction.CANCEL:
            cmd = "Отмена"
        else:
            cmd = f"/{action.value}"
        data_str = data if data else ""
        print(f"  - {cmd} {data_str}")

    print("\n" + "=" * 70)
    print("2. ГЕНЕРАТОР СЦЕНАРИЕВ")
    print("=" * 70)

    scenarios = ScenarioGenerator.generate_all_scenarios()
    print(f"\nДоступно сценариев: {len(scenarios)}")

    for sc in scenarios:
        cmds = [c.command for c in sc.commands]
        print(f"\n  {sc.name}:")
        print(f"    Команды: {cmds}")

    print("\n" + "=" * 70)
    print("3. ВАЛИДАТОР ОТВЕТОВ")
    print("=" * 70)

    test_responses = [
        ("Добро пожаловать в бот!", "welcome"),
        ("Список задач: #1, #2, #3", "task_list"),
        ("Задача #42 добавлена", "task_added"),
        ("Экспорт в CSV файл", "csv_export"),
    ]

    print("\nПроверка ответов бота:")
    for response, expected_type in test_responses:
        is_valid, error = ResponseValidator.validate_response(response, expected_type)
        status = "OK" if is_valid else "FAIL"
        print(f"  [{status}] '{response[:40]}...' -> {expected_type}")

    print("\nИзвлечение ID задач:")
    response = "Задачи #1, #5, #42 созданы успешно"
    task_ids = ResponseValidator.extract_task_ids(response)
    print(f"  Из '{response}'")
    print(f"  Найдены ID: {task_ids}")

    print("\nОпределение статуса:")
    status_tests = [
        "Задача в ожидании",
        "Задача в работе",
        "Задача выполнена",
        "Задача отменена"
    ]
    for st in status_tests:
        status = ResponseValidator.extract_status(st)
        print(f"  '{st}' -> {status}")

    print("\n" + "=" * 70)
    print("4. ПРИМЕРЫ ТЕСТОВЫХ КОМАНД")
    print("=" * 70)

    # Примеры команд из сценариев
    example_scenarios = [
        "basic_workflow",
        "add_tasks", 
        "full_user_journey"
    ]

    for sc_name in example_scenarios:
        sc = ScenarioGenerator.generate_scenario(sc_name)
        print(f"\nСценарий: {sc_name}")
        for cmd in sc.commands:
            input_preview = cmd.input_data[:25] + "..." if len(cmd.input_data) > 25 else cmd.input_data
            print(f"  Команда: {cmd.command}")
            if cmd.input_data:
                print(f"    Ввод: {input_preview}")
            print(f"    Ожидаемый ответ: {cmd.expected_responses}")


if __name__ == "__main__":
    main()

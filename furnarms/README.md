# Furniture & Arms (Forge 1.12.2)

Мебель: стол, стул, лампа. Оружие: M4A1, Kar98k, Desert Eagle (3D OBJ-модели), стальной меч, боевой топор.

## Сборка jar
1. JDK 8.
2. Скачайте Forge MDK 1.12.2-14.23.5.2860 (files.minecraftforge.net), распакуйте.
3. Замените в MDK папку `src` и файл `build.gradle` на файлы из этого проекта.
4. `gradlew setupDecompWorkspace`, затем `gradlew build` -> jar в `build/libs`.
5. Положите jar в папку `mods` клиента Forge 1.12.2.

Запуск для теста без сборки: `gradlew runClient`.

Альтернатива: GitHub Actions (`.github/workflows/build.yml`) - залейте проект в репозиторий, jar появится во вкладке Actions -> Artifacts.

## Управление
- M4A1: ПКМ зажать - огонь; Shift+ПКМ - перезарядка.
- Kar98k: ПКМ - выстрел; Shift - прицел; перезарядка автоматически при пустом магазине.
- Desert Eagle: ПКМ - выстрел; Shift+ПКМ - перезарядка.
- Патроны: порох + самородок (железный/золотой), крафт без станка.

## Модели
`blender/` - OBJ + PNG для импорта в Blender. `tools/` - Python-генераторы моделей.
Если текстура на оружии перевёрнута - в `models/item/*.json` смените `"flip-v": true` на `false`.

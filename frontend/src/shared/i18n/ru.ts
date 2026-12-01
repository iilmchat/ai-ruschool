/**
 * Словарь русских строк интерфейса (RU — единственный язык MVP, ADR-007).
 *
 * Правила (RULES § 2.1):
 * - в компонентах нет UI-строк «в лоб» — только ключи из этого словаря;
 * - идентификаторы — латиница, текст — кириллица, алфавиты не смешиваются;
 * - подстановки оформляются как `{name}` и передаются вторым аргументом `t`.
 */
export const ru = {
  // --- Общее ---
  "app.name": "ai-ruschool",
  "app.tagline": "Школа, в которой интересно",
  "skip.link": "Перейти к содержимому",
  "common.loading": "Загрузка…",
  "common.retry": "Попробовать снова",
  "common.back": "Назад",
  "common.close": "Закрыть",
  "common.cancel": "Отмена",
  "common.required": "обязательно",
  "common.optional": "необязательно",
  "common.demo": "Демо-доступ",
  "common.networkError": "Сеть недоступна. Проверьте подключение и попробуйте ещё раз.",
  "common.unknownError": "Что-то пошло не так. Попробуйте ещё раз.",

  // --- Навигация ---
  "nav.label": "Основная навигация",
  "nav.dashboard": "Главная",
  "nav.homework": "Домашние задания",
  "nav.teacher": "Кабинет учителя",
  "nav.login": "Войти",
  "nav.join": "Войти по коду",
  "nav.register": "Регистрация",
  "nav.logout": "Выйти",
  "nav.logoutLoading": "Выходим…",
  "user.greeting": "Привет, {name}!",
  "role.student": "Ученик",
  "role.teacher": "Учитель",
  "role.parent": "Родитель",
  "role.admin": "Администратор",
  "footer.copyright": "© 2026 RuChating (iilmchat) · ai-ruschool v0.1.0",
  "footer.note": "Сделано с заботой о детях",

  // --- Публичная главная ---
  "home.title": "Учиться — это интересно!",
  "home.lead": "Уроки, задания и добрые подсказки для начальной школы. Маленькие шаги — большие победы.",
  "home.cta.join": "Войти по коду класса",
  "home.cta.login": "Вход для взрослых",
  "home.card.lessons.title": "Уроки с примерами",
  "home.card.lessons.text": "Короткая теория и понятные примеры — без спешки и страха ошибиться.",
  "home.card.check.title": "Проверка сразу",
  "home.card.check.text": "После ответа сразу видно результат и что стоит повторить.",
  "home.card.pace.title": "Спокойный темп",
  "home.card.pace.text": "Можно пробовать снова. Ошибка — это часть учёбы, а не приговор.",

  // --- Вход (взрослые) ---
  "login.title": "Вход",
  "login.subtitle": "Для учителей и родителей",
  "login.email": "Электронная почта",
  "login.emailPlaceholder": "name@school.ru",
  "login.password": "Пароль",
  "login.submit": "Войти",
  "login.loading": "Входим…",
  "login.or": "или",
  "login.studentLink": "Ученику — вход по коду класса",
  "login.registerLink": "Ещё нет аккаунта? Зарегистрироваться",
  "login.demo.title": "Демо-вход учителя",
  "login.demo.text": "Email: teacher@ruschool.dev · пароль: teacher123",
  "login.error.invalid": "Не получилось войти. Проверьте email и пароль.",
  "login.success": "С возвращением!",

  // --- Вход ученика ---
  "join.title": "Вход ученика",
  "join.subtitle": "Попросите у учителя код класса, логин и пароль.",
  "join.code": "Код класса",
  "join.codePlaceholder": "MAT-1A",
  "join.codeHint": "Код пишется латинскими буквами и цифрами",
  "join.login": "Логин",
  "join.loginPlaceholder": "masha",
  "join.loginHint": "Логин придумал учитель",
  "join.password": "Пароль",
  "join.submit": "Войти в класс",
  "join.loading": "Открываем класс…",
  "join.teacherLink": "Я учитель — войти по email",
  "join.demo.title": "Демо-вход ученика",
  "join.demo.text": "Код: MAT-1A · логин: masha · пароль: masha123",
  "join.error.invalid": "Проверьте код класса, логин и пароль. Если не получается — спросите учителя.",
  "join.success": "Ты в классе!",

  // --- Регистрация ---
  "register.title": "Регистрация",
  "register.subtitle": "Для учителей и родителей. Учеников в класс добавляет учитель.",
  "register.role": "Кто вы?",
  "register.role.teacher": "Учитель",
  "register.role.teacherHint": "Создаю классы и задания",
  "register.role.parent": "Родитель",
  "register.role.parentHint": "Слежу за прогрессом ребёнка",
  "register.name": "Как вас зовут",
  "register.namePlaceholder": "Анна Петровна",
  "register.nameHint": "Это имя увидят ученики и коллеги",
  "register.email": "Электронная почта",
  "register.password": "Пароль",
  "register.passwordHint": "Не короче 6 символов",
  "register.submit": "Создать аккаунт",
  "register.loading": "Создаём аккаунт…",
  "register.haveAccount": "Уже есть аккаунт? Войти",
  "register.studentNote": "Вы ученик?",
  "register.studentLink": "Вход по коду класса",
  "register.success": "Аккаунт создан! Добро пожаловать.",
  "register.error.emailTaken": "Этот email уже занят. Попробуйте войти или укажите другой.",

  // --- Валидация форм ---
  "validation.required": "Заполните это поле",
  "validation.emailRequired": "Введите email",
  "validation.emailInvalid": "Похоже, в email ошибка. Например: name@school.ru",
  "validation.passwordRequired": "Введите пароль",
  "validation.passwordLength": "Пароль — не короче 6 символов",
  "validation.nameRequired": "Напишите, как вас зовут",
  "validation.nameLength": "Имя — от 2 до 60 символов",
  "validation.codeRequired": "Введите код класса",
  "validation.codeFormat": "Код класса — от 3 до 32 символов: буквы, цифры и дефис",
  "validation.loginRequired": "Введите логин",
  "validation.loginLength": "Логин — от 2 до 32 символов",

  // --- Дашборд ---
  "dashboard.title": "Моя главная",
  "dashboard.studentLead": "Сегодня можно сделать один маленький шаг — и стать чуть сильнее.",
  "dashboard.teacherLead": "Класс ждёт новых заданий, а ученики — вашей поддержки.",
  "dashboard.parentLead": "Здесь появится прогресс вашего ребёнка.",
  "dashboard.continue.title": "Продолжить урок",
  "dashboard.continue.text": "Тема: «Числа от 1 до 10»",
  "dashboard.continue.action": "Открыть урок",
  "dashboard.homework.title": "Домашнее задание",
  "dashboard.homework.text": "Список заданий и сроки выполнения",
  "dashboard.homework.action": "Посмотреть",
  "dashboard.teacher.title": "Мой класс",
  "dashboard.teacher.text": "Ученики, инвайт-код и прогресс класса",
  "dashboard.teacher.action": "Открыть кабинет",
  "dashboard.progress.title": "Мой прогресс",
  "dashboard.progress.text": "Скоро здесь появятся звёздочки за пройденные уроки.",
  "dashboard.empty": "Пока пусто — но это ненадолго!",

  // --- Урок ---
  "lesson.title": "Урок",
  "lesson.subtitle": "Номер урока: {id}",
  "lesson.soon.title": "Урок уже готовится",
  "lesson.soon.text": "Совсем скоро здесь появятся теория, примеры и задания.",
  "lesson.back": "Вернуться на главную",

  // --- Домашние задания ---
  "homework.title": "Домашние задания",
  "homework.subtitle": "Сделайте задание до срока — и получите звёздочку.",
  "homework.empty.title": "Пока заданий нет",
  "homework.empty.text": "Когда учитель назначит домашнее задание, оно появится здесь.",

  // --- Кабинет учителя ---
  "teacher.title": "Кабинет учителя",
  "teacher.subtitle": "Класс, ученики и приглашения.",
  "teacher.class.title": "Мой класс",
  "teacher.class.grade": "Класс: {grade}",
  "teacher.class.members": "Учеников: {count}",
  "teacher.class.invite": "Код для входа",
  "teacher.class.inviteHint": "Передайте код ученикам вместе с логином и паролем.",
  "teacher.empty.title": "Классов пока нет",
  "teacher.empty.text": "Создание класса появится в следующем обновлении.",
  "teacher.retry": "Обновить",
  "teacher.error": "Не удалось загрузить класс. Попробуйте ещё раз.",

  // --- 404 ---
  "notFound.title": "Страница потерялась",
  "notFound.text": "Такой страницы нет. Вернёмся на главную?",
  "notFound.action": "На главную",

  // --- Модальное окно / подсказки ---
  "modal.close": "Закрыть окно",
  "modal.help.title": "Как устроена школа",
  "modal.help.body": "Учитель создаёт класс и задания. Ученик входит по коду класса, проходит уроки и видит результат сразу.",
} as const;

export type TranslationKey = keyof typeof ru;
export type TranslationParams = Record<string, string | number>;

/** Подставляет `{name}`-параметры в строку словаря. */
export function translate(key: TranslationKey, params?: TranslationParams): string {
  const template: string = ru[key];
  if (!params) {
    return template;
  }
  return template.replace(/\{(\w+)\}/g, (match, name: string) =>
    Object.prototype.hasOwnProperty.call(params, name) ? String(params[name]) : match,
  );
}

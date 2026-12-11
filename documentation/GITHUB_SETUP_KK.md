# GitHub Actions-ты іске қосу нұсқаулығы (Requires Manual Action)

**Неге қолмен?** Репозиторийді GitHub-қа жүктеу үшін сіздің GitHub аккаунтыңыздың авторизациясы қажет.
Бұл компьютерде `gh` CLI және GitHub тіркелгі деректері жоқ, сондықтан Claude бұл қадамды өзі орындай алмайды.
Барлық pipeline кезеңдері локалды түрде нақты орындалды: `python ci_local.py --demo` → `reports/ci/summary.json`.

## 1. Репозиторий жасау
1. https://github.com/new → атауы `QonaqHub_Exam` → **Private** → *Create repository* (README қоспаңыз).

## 2. Кодты жүктеу (Терминал)
```bash
cd ~/Desktop/QonaqHub_Exam
git remote add origin https://github.com/<сіздің-логин>/QonaqHub_Exam.git
git push -u origin main
git push origin regression/max-nights-20 ci/failing-demo
```
Құпиясөз сұралса — GitHub **Personal Access Token** (Settings → Developer settings → Tokens, `repo` және `workflow` рұқсаттары).
`.env` файлы `.gitignore`-да — құпиялар жүктелмейді.

## 3. Pipeline-ды көру
* **Actions** қойындысы → `CI` және `Security` workflow-лары автоматты іске қосылады (push).
* **Упавший pipeline**: `ci/failing-demo` веткасының бірінші коммиті (жеңілдік 15 %) → *Testing* кезеңі қызыл.
  Көрсету үшін: Actions → CI → *Run workflow* → ветка `ci/failing-demo`, немесе `git push` кезінде ол автоматты іске қосылады.
* **Успешный pipeline**: `main` ветка (барлық кезең жасыл).
* Artifacts: әр run бетінің төменгі жағында `test-reports`, `static-analysis`, `security-reports`, `docker-image`, `zap-baseline-report`.

## 4. Pull Request (Code Review үлгісі)
```bash
git checkout -b feature/review-demo
# кішкене өзгеріс → commit → push
git push -u origin feature/review-demo
```
GitHub → *Compare & pull request* → үлгі `.github/pull_request_template.md` автоматты толтырылады.

## 5. Скриншоттар
Actions бетінің (қызыл және жасыл run) скриншоттарын `screenshots/github/` қалтасына сақтаңыз — QA Center оларды 14 және 19-тапсырма беттерінде көрсетеді.

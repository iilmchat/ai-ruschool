import { useState, type FormEvent } from "react";
import {
  api,
  type Assignment,
  type AssignmentKind,
  type ClassSummary,
  type CourseLesson,
} from "../../shared/api";
import { useT } from "../../shared/i18n";
import { Alert, Button, Input } from "../../shared/ui";

interface AssignmentFormProps {
  classes: ClassSummary[];
  lessons: CourseLesson[];
  selectedClassId?: string;
  onCreated(assignment: Assignment): void;
}

/** Форма назначения: класс, урок, вид и срок (POST /assignments). */
export function AssignmentForm({
  classes,
  lessons,
  selectedClassId,
  onCreated,
}: AssignmentFormProps) {
  const t = useT();
  const [classId, setClassId] = useState(selectedClassId ?? classes[0]?.id ?? "");
  const [lessonId, setLessonId] = useState(lessons[0]?.slug ?? "");
  const [kind, setKind] = useState<AssignmentKind>("homework");
  const [due, setDue] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  const submit = async (event: FormEvent<HTMLFormElement>): Promise<void> => {
    event.preventDefault();
    setBusy(true);
    setError(null);
    setSuccess(false);
    try {
      const created = await api.createAssignment({
        classId,
        lessonId,
        kind,
        dueAt: due.length > 0 ? new Date(due).toISOString() : null,
      });
      setSuccess(true);
      onCreated(created);
    } catch {
      setError(t("teacher.create.error"));
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className="teacher-form" onSubmit={(event) => void submit(event)}>
      {error ? <Alert variant="error">{error}</Alert> : null}
      {success ? <Alert variant="success">{t("teacher.create.success")}</Alert> : null}

      <div className="ui-field">
        <label className="ui-field__label" htmlFor="assignment-class">
          {t("teacher.class.select")}
        </label>
        <select
          id="assignment-class"
          className="ui-input"
          value={classId}
          onChange={(event) => setClassId(event.target.value)}
          required
        >
          {classes.map((cls) => (
            <option key={cls.id} value={cls.id}>
              {cls.name}
            </option>
          ))}
        </select>
      </div>

      <div className="ui-field">
        <label className="ui-field__label" htmlFor="assignment-lesson">
          {t("teacher.create.lesson")}
        </label>
        <select
          id="assignment-lesson"
          className="ui-input"
          value={lessonId}
          onChange={(event) => setLessonId(event.target.value)}
          required
        >
          {lessons.map((lesson) => (
            <option key={lesson.id} value={lesson.slug}>
              {lesson.title}
            </option>
          ))}
        </select>
      </div>

      <fieldset className="ui-field teacher-form__kind">
        <legend className="ui-field__label">{t("teacher.create.kind")}</legend>
        <label className="choice">
          <input
            type="radio"
            name="assignment-kind"
            value="classwork"
            checked={kind === "classwork"}
            onChange={() => setKind("classwork")}
          />
          <span className="choice__text">{t("teacher.create.kind.classwork")}</span>
        </label>
        <label className="choice">
          <input
            type="radio"
            name="assignment-kind"
            value="homework"
            checked={kind === "homework"}
            onChange={() => setKind("homework")}
          />
          <span className="choice__text">{t("teacher.create.kind.homework")}</span>
        </label>
      </fieldset>

      <Input
        id="assignment-due"
        label={t("teacher.create.due")}
        hint={t("teacher.create.dueHint")}
        type="datetime-local"
        value={due}
        onChange={(event) => setDue(event.target.value)}
      />

      <Button type="submit" size="lg" loading={busy} disabled={!classId || !lessonId}>
        {busy ? t("teacher.create.submitting") : t("teacher.create.submit")}
      </Button>
    </form>
  );
}

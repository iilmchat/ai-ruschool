import { Link } from "react-router-dom";
import type { CourseSummary } from "../../shared/api";
import { useT } from "../../shared/i18n";
import { CourseLevelBadge } from "./CourseLevelBadge";
import type { CourseLevelFilter } from "./courseUtils";

interface CourseCardProps {
  course: CourseSummary;
  filter: CourseLevelFilter;
}

/** Карточка каталога: title, уровень, модули и уроки. */
export function CourseCard({ course, filter }: CourseCardProps) {
  const t = useT();
  return (
    <li className="course-card">
      <Link
        className="course-card__link"
        to={`/courses/${encodeURIComponent(course.id)}`}
        state={{ level: filter }}
      >
        <div className="course-card__head">
          <h3>{course.title}</h3>
          <CourseLevelBadge level={course.level} />
        </div>
        <p className="course-card__meta">
          {t("catalog.card.meta", {
            units: course.unitsCount,
            lessons: course.lessonsCount,
          })}
        </p>
      </Link>
    </li>
  );
}

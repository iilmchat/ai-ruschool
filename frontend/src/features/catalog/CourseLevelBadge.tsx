import type { CourseLevel } from "../../shared/api";
import { useT } from "../../shared/i18n";
import { StatusBadge } from "../../shared/ui";
import { courseLevelLabelKey } from "./courseUtils";

interface CourseLevelBadgeProps {
  level: CourseLevel;
  className?: string;
}

/** Текстовый бейдж уровня: advanced — акцентный, base — нейтральный. */
export function CourseLevelBadge({ level, className }: CourseLevelBadgeProps) {
  const t = useT();
  return (
    <StatusBadge
      variant={level === "advanced" ? "info" : "neutral"}
      className={className}
    >
      {t(courseLevelLabelKey(level))}
    </StatusBadge>
  );
}

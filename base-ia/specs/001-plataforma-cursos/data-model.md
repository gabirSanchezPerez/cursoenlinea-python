# Modelo de datos — Spec 001

Convenciones: PK `id` autoincremental, `created_at`/`updated_at` en todas las tablas, borrado lógico donde se indique, InnoDB + utf8mb4.

## Entidades

### User (accounts)
`email` (único), `first_name`, `last_name`, `role` (`admin`|`instructor`|`student`), `is_active`.

### Course (courses)
`title`, `slug` (único), `description`, `cover_image`, `status` (`draft`|`published`|`archived`), `instructor` → User.

### Enrollment (enrollments)
`student` → User, `course` → Course, `status` (`active`|`dropped`), `enrolled_at`. Único (`student`,`course`).

### Material (materials)
`course` → Course, `title`, `description`, `type` (`video_file`|`youtube`|`document`), `file` (nullable), `youtube_id` (nullable), `order`, `is_published`.
Regla: `video_file`/`document` requieren `file`; `youtube` requiere `youtube_id`.

### MaterialProgress (enrollments)
`student` → User, `material` → Material, `completed_at`. Único (`student`,`material`).

### Activity (activities)
`course` → Course, `title`, `instructions`, `due_at`, `max_score`, `allow_late` (bool), `allowed_extensions`, `max_file_mb`.

### Submission (activities)
`activity` → Activity, `student` → User, `submitted_at`, `is_late` (bool), `status` (`submitted`|`graded`). Único (`activity`,`student`).

### SubmissionFile (activities)
`submission` → Submission, `file`, `original_name`, `size_bytes`.

### Grade (grades)
`submission` → Submission (1:1), `score` (decimal 5,2), `feedback`, `graded_by` → User, `graded_at`.

### GradeHistory (grades)
`grade` → Grade, `previous_score`, `new_score`, `changed_by` → User, `changed_at`.

## Relaciones
```
User 1─N Course (instructor)
User N─N Course (vía Enrollment)
Course 1─N Material
Course 1─N Activity
Activity 1─N Submission ─ 1 Grade ─ N GradeHistory
Submission 1─N SubmissionFile
```

## Índices sugeridos
- `Enrollment(course, status)`, `Material(course, order)`, `Submission(activity, status)`, `Grade(submission)`.

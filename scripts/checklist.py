"""Build an unchecked verification checklist for a platform and task."""

from _retrieval import parser, run


def main():
    cli = parser("checklist", "Build a task-specific verification checklist.", task_options=True)
    args = cli.parse_args()
    return run(args, cli, recommendation=True, checklist=True)


if __name__ == "__main__":
    raise SystemExit(main())

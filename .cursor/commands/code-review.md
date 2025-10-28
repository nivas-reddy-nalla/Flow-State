# Code Review

## Overview

Perform a thorough code review that verifies functionality, maintainability, and
security before approving a change. Focus on architecture, readability,
performance implications, and provide actionable suggestions for improvement.

## CodeRabbit CLI Tool

Utilize the CodeRabbit CLI to analyze and address PR comments efficiently.
Before running coderabbit, run the following command:

```zsh
export NODE_TLS_REJECT_UNAUTHORIZED=0 coderabbit
```

### Available Commands

- **`coderabbit`** - Run code review (interactive mode by default)
- **`coderabbit --plain`** - Output detailed feedback in plain text format
- **`coderabbit --prompt-only`** - Show minimal output optimized for AI agents
- **`coderabbit auth`** - Authentication commands
- **`coderabbit review`** - AI-driven code reviews with interactive or plain text output
- **`cr`** - Short alias for all coderabbit commands

### Command Options

- **`-t, --type <type>`** - Review type: `all`, `committed`, `uncommitted` (default: "all")
- **`-c, --config <files...>`** - Additional instructions for CodeRabbit AI (e.g., claude.md, coderabbit.yaml)
- **`--base <branch>`** - Base branch for comparison
- **`--base-commit <commit>`** - Base commit on current branch for comparison
- **`--cwd <path>`** - Working directory path
- **`--no-color`** - Disable colored output

### Example Usage

```zsh
# Run interactive review on all changes
coderabbit

# Plain text output for uncommitted changes
coderabbit --plain -t uncommitted

# Review with custom config optimized for AI
coderabbit --prompt-only -c claude.md

# Compare against specific base branch
coderabbit --base main -t committed
```

## Steps

1. **Understand the change**
    - Read the PR description and related issues for context
    - Identify the scope of files and features impacted
    - Note any assumptions or questions to clarify with the author
2. **Validate functionality**
    - Confirm the code delivers the intended behavior
    - Exercise edge cases or guard conditions mentally or by running locally
    - Check error handling paths and logging for clarity
3. **Assess quality**
    - Ensure functions are focused, names are descriptive, and code is readable
    - Watch for duplication, dead code, or missing tests
    - Verify documentation and comments reflect the latest changes
4. **Review security and risk**
    - Look for injection points, insecure defaults, or missing validation
    - Confirm secrets or credentials are not exposed
    - Evaluate performance or scalability impacts of the change

## Review Checklist

### Functionality

- [ ] Intended behavior works and matches requirements
- [ ] Edge cases handled gracefully
- [ ] Error handling is appropriate and informative

### Code Quality

- [ ] Code structure is clear and maintainable
- [ ] No unnecessary duplication or dead code
- [ ] Tests/documentation updated as needed

### Security & Safety

- [ ] No obvious security vulnerabilities introduced
- [ ] Inputs validated and outputs sanitized
- [ ] Sensitive data handled correctly

## Additional Review Notes

- Architecture and design decisions considered
- Performance bottlenecks or regressions assessed
- Coding standards and best practices followed
- Resource management, error handling, and logging reviewed
- Suggested alternatives, additional test cases, or documentation updates
  captured

Provide constructive feedback with concrete examples and actionable guidance for
the author.

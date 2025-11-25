# Git Commit Message Guide

## Quick Examples (Short English)

### Common Types
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation
- `refactor:` - Code refactoring
- `perf:` - Performance improvement
- `test:` - Test related

## Short Examples

### For your current changes:

**Option 1: Simple**
```bash
git commit -m "fix: fix fund data fetching and parsing"
```

**Option 2: More specific**
```bash
git commit -m "fix: fix API data parsing and code structure"
```

**Option 3: Detailed**
```bash
git commit -m "fix: fix fund data fetching issues

- Fix JSONP parsing logic
- Fix code structure errors
- Add debug logging
- Add API test tool"
```

## Quick Commands

```bash
# View changes
git status

# Add all changes
git add .

# Commit (choose one)
git commit -m "fix: fix fund data fetching"
# or
git commit -m "fix: fix API parsing and add test tools"
```

## Common Patterns

- `fix: fix data fetching bug`
- `feat: add API test tool`
- `docs: update README`
- `refactor: improve data parser`
- `fix: fix syntax error`

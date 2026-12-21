#!/usr/bin/env bash
# Print a short fingerprint of the files that decide a repo's format/lint/typecheck/test commands.
# Usage: stack-fingerprint.sh [repo-dir]   (default: current directory)
cd "${1:-.}" 2>/dev/null || exit 2
files=$(ls Makefile makefile package.json pyproject.toml setup.cfg tox.ini Cargo.toml go.mod \
  composer.json Gemfile pom.xml build.gradle CLAUDE.md .eslintrc* .prettierrc* ruff.toml 2>/dev/null | sort)
[ -z "$files" ] && { echo none; exit 0; }
echo "$files" | xargs shasum 2>/dev/null | shasum | cut -c1-16

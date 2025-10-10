# Security Cleanup Checklist - Before Making Repo Public

## 🚨 CRITICAL ACTIONS REQUIRED

### 1. Revoke Exposed API Key
- [ ] **IMMEDIATE:** Revoke/rotate the exposed API key (sk-REDACTED) on your LiteLLM server
- [ ] Verify the key no longer works after rotation
- [ ] Generate a new key for local development (store in environment variable)

### 2. Remove Sensitive Files from Git History

The file `opencode.json` with the API key has been committed to git history (commit: 0c85b4ed6500cb8503d689f95aba7b26479e1143).

**Option A: Using BFG Repo-Cleaner (Recommended)**
```bash
# Install BFG
brew install bfg  # or download from https://rtyley.github.io/bfg-repo-cleaner/

# Backup your repo first!
cd /Users/nivasreddy.n/Desktop
cp -r FlowState FlowState-backup

# Remove the file from history
cd FlowState
bfg --delete-files opencode.json

# Clean up
git reflog expire --expire=now --all
git gc --prune=now --aggressive
```

**Option B: Using git-filter-repo**
```bash
# Install git-filter-repo
pip3 install git-filter-repo

# Remove the file
git filter-repo --path opencode.json --invert-paths --force

# This rewrites history, so use with caution!
```

### 3. Clean Up Company-Specific Test Data

Files containing Swiggy internal infrastructure details have been committed:

```bash
# These files contain internal Swiggy URLs and service names:
backend/pipeline_tests/easyocr_test_20250821_203159/edge_browser_test/2_ocr_output.json
backend/pipeline_tests/easyocr_test_20250821_203159/edge_browser_test/3_extracted_text.txt
backend/pipeline_tests/easyocr_test_20250821_203159/edge_browser_test/4_llm_prompt.txt
```

**Actions:**
- [ ] Remove these test directories from git history using similar approach as above
- [ ] OR manually review and sanitize the test data
- [ ] Replace with generic/anonymized test data if needed for documentation

```bash
# Remove entire pipeline_tests directory from history
git filter-repo --path backend/pipeline_tests --invert-paths --force

# Remove backend-test-logs from history
git filter-repo --path backend/backend-test-logs --invert-paths --force
```

### 4. Update .gitignore (Already Done ✅)

The following has been added to `.gitignore`:
- `opencode.json`
- `dots.ocr/`
- `backend/pipeline_tests/`
- `backend/backend-test-logs/`

### 5. Create Environment Variable Configuration

Create a `.env.example` file for users to reference:

```bash
# Copy this to .env and fill in your actual values
# .env is already in .gitignore

# LiteLLM Configuration (for opencode.json)
LITELLM_BASE_URL=https://your-litellm-endpoint
LITELLM_API_KEY=your-api-key-here

# Add any other sensitive configuration here
```

## 📋 VERIFICATION CHECKLIST

Before making the repository public:

### Files & Configuration
- [ ] `opencode.json` removed from git history
- [ ] New `opencode.json.example` template exists (without secrets)
- [ ] API key rotated on LiteLLM server
- [ ] Test data with company info removed from history
- [ ] `.gitignore` updated (already done ✅)
- [ ] No `.env` files committed
- [ ] No database files (`.db`, `.sqlite`) committed

### Code Review
- [ ] No hardcoded passwords, tokens, or API keys in code
- [ ] No internal company URLs or service names in code
- [ ] No personal email addresses or identifiable information
- [ ] README doesn't reference internal company systems

### Testing
- [ ] Clone repo to a fresh directory
- [ ] Search for sensitive terms: `swiggy`, `swiggyops`, API keys
- [ ] Verify the app runs without company-specific configuration

### Documentation
- [ ] README has clear setup instructions
- [ ] Security policy documented (optional: create SECURITY.md)
- [ ] Contributing guidelines (optional: CONTRIBUTING.md)
- [ ] License file appropriate for public release

## 🛠️ COMMANDS TO RUN

```bash
# 1. Backup your repository
cd /Users/nivasreddy.n/Desktop
cp -r FlowState FlowState-backup

# 2. Go to your repo
cd FlowState

# 3. Remove opencode.json from git (current state)
git rm --cached opencode.json

# 4. Commit the gitignore changes
git add .gitignore opencode.json.example SECURITY_CLEANUP_CHECKLIST.md
git commit -m "chore: remove sensitive files and update gitignore for public release"

# 5. Clean git history (DESTRUCTIVE - make sure you have a backup!)
# Use BFG or git-filter-repo as shown above

# 6. After cleaning history, force push to your remote (if applicable)
# WARNING: This will rewrite history on remote!
git push origin main --force

# 7. Final verification
git log --all --full-history --oneline -- opencode.json
# Should return empty if successfully removed from history
```

## 🔍 SEARCH FOR REMAINING ISSUES

Run these commands to verify no sensitive data remains:

```bash
# Search for potential API keys
grep -r "sk-[a-zA-Z0-9]\{20,\}" . --exclude-dir=node_modules --exclude-dir=venv --exclude-dir=.git

# Search for company references
grep -ri "swiggy\|swiggyops" . --exclude-dir=node_modules --exclude-dir=venv --exclude-dir=.git

# Search for common secret patterns
grep -ri "api[_-]\?key\|secret\|password\|token" . --include="*.json" --include="*.yaml" --include="*.yml" --exclude-dir=node_modules --exclude-dir=venv
```

## 📚 ADDITIONAL SECURITY RECOMMENDATIONS

### For Public Release
1. **Add a LICENSE file** - Choose appropriate open-source license
2. **Create SECURITY.md** - Document how to report security vulnerabilities
3. **Review dependencies** - Ensure all dependencies are appropriate for public use
4. **Remove any TODO/FIXME** - That reference internal systems or sensitive info
5. **Check commit messages** - For any that might reference internal systems

### Ongoing Security
1. **Enable GitHub Security Features** (if using GitHub):
   - Dependabot alerts
   - Secret scanning
   - Code scanning
2. **Set up pre-commit hooks** - To prevent accidental commits of secrets
3. **Use environment variables** - For all configuration
4. **Regular security audits** - Run security scans periodically

## ⚠️ IMPORTANT NOTES

- **BACKUP EVERYTHING** before running git history rewriting commands
- History rewriting changes all commit hashes - coordinate with any collaborators
- After history rewrite, all local clones will need to be re-cloned
- Consider creating a fresh repo if history is too complicated to clean

## 🎯 ESTIMATED RISK AFTER CLEANUP

After completing all steps above:
- ✅ **LOW RISK** for accidental exposure
- ✅ Safe for public release
- ✅ No active credentials exposed
- ✅ No company-specific data visible

---

**Status:** ⚠️ **NOT YET SAFE FOR PUBLIC RELEASE**

Complete all checkboxes above before making this repository public.

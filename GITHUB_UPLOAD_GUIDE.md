# 🚀 GitHub Upload Guide for CV Analyzer AI

## Step 1: Create a New Repository on GitHub

1. **Go to GitHub.com** and sign in to your account
2. **Click the "+" icon** in the top right corner
3. **Select "New repository"**
4. **Repository Details:**
   - **Repository name**: `cv-analyzer-ai` (or choose your preferred name)
   - **Description**: `🧠 AI-powered CV analyzer using Llama 3.2 and HuggingFace datasets`
   - **Visibility**: Choose Public or Private
   - **DO NOT** initialize with README, .gitignore, or license (we already have these)

5. **Click "Create repository"**

## Step 2: Connect Your Local Repository to GitHub

After creating the repository, GitHub will show you commands. Use these commands in your terminal:

### Option A: If you want to use HTTPS (recommended for beginners)

```bash
cd "/Users/ashanwickramanayaka/files/CV analyzer"

# Add GitHub as remote origin (replace 'yourusername' with your GitHub username)
git remote add origin https://github.com/yourusername/cv-analyzer-ai.git

# Set the default branch name
git branch -M main

# Push your code to GitHub
git push -u origin main
```

### Option B: If you prefer SSH (requires SSH key setup)

```bash
cd "/Users/ashanwickramanayaka/files/CV analyzer"

# Add GitHub as remote origin (replace 'yourusername' with your GitHub username)
git remote add origin git@github.com:yourusername/cv-analyzer-ai.git

# Set the default branch name  
git branch -M main

# Push your code to GitHub
git push -u origin main
```

## Step 3: Verify the Upload

1. **Refresh your GitHub repository page**
2. **You should see all your files uploaded**
3. **The README.md will display automatically**

## Step 4: Future Updates

When you make changes to your code:

```bash
# Add changes to staging
git add .

# Commit changes with descriptive message
git commit -m "Add new feature: [description]"

# Push to GitHub
git push origin main
```

## Common Issues & Solutions

### Issue 1: Authentication Required
If you get authentication errors:
- For HTTPS: GitHub will prompt for your username and password/token
- For SSH: You need to set up SSH keys first

### Issue 2: Repository Name Conflict
If the repository name already exists:
- Choose a different name like `cv-analyzer-ai-v2` or `my-cv-analyzer`
- Update the remote URL accordingly

### Issue 3: Branch Name Mismatch
If you get branch errors:
```bash
git branch -M main
git push -u origin main
```

## GitHub Repository Settings

### Recommended Settings:
1. **Add Topics**: Go to repository → Settings → Add topics: `ai`, `cv-analysis`, `python`, `flask`, `machine-learning`, `nlp`
2. **Enable Issues**: For bug reports and feature requests
3. **Add Description**: Include the description you used during creation
4. **Set Up Pages** (optional): To host a demo site

### Security:
- Never commit your `.env` file with real API keys
- The `.gitignore` file already protects sensitive files

## Next Steps After Upload:

1. **Share Your Repository**: 
   - Add the GitHub URL to your portfolio
   - Share on social media/LinkedIn

2. **Enable GitHub Pages** (optional):
   - Go to Settings → Pages
   - Choose source branch
   - Get a live demo URL

3. **Add Badges** to README:
   - Build status
   - License
   - Version
   - Downloads

4. **Set Up GitHub Actions** (advanced):
   - Automated testing
   - Code quality checks
   - Deployment automation

## Example Commands (Replace 'yourusername'):

```bash
# Navigate to project directory
cd "/Users/ashanwickramanayaka/files/CV analyzer"

# Add your GitHub repository as remote
git remote add origin https://github.com/yourusername/cv-analyzer-ai.git

# Change branch name to main
git branch -M main

# Push to GitHub
git push -u origin main
```

## 🎉 You're Done!

Once uploaded, your repository will be live at:
`https://github.com/yourusername/cv-analyzer-ai`

Your professional AI project is now showcased on GitHub! 🌟
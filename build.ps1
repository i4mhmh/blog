# 本机全局 Hugo 是 0.171（0.170 起移除了 libsass），
# 而 themes/FixIt 这套旧主题的 SCSS 管线依赖 libsass，
# 所以这里固定用 0.157.0 extended 构建。
# 用法：.\build.ps1 --minify --gc   或   .\build.ps1 server
$hugo = "C:\Users\M0nk3y\tools\hugo-0.157\hugo.exe"
if (-not (Test-Path $hugo)) {
    Write-Error "未找到 Hugo 0.157.0：$hugo"
    exit 1
}
& $hugo @args

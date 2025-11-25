@echo off
echo 正在清除缓存...
if exist cache (
    rmdir /s /q cache
    echo 缓存已清除！
) else (
    echo 缓存目录不存在，无需清除
)
echo.
pause


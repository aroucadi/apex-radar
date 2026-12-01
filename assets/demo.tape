# VHS Recording Script for Apex Radar Terminal Demo
# Requires: charmbracelet/vhs (https://github.com/charmbracelet/vhs)
# Usage: vhs assets/demo.tape -> outputs assets/demo.gif & assets/demo.mp4

Output assets/demo.gif
Output assets/demo.mp4

Set Shell "bash"
Set FontSize 14
Set Width 1200
Set Height 680
Set Padding 20
Set Theme "Catppuccin Macchiato"
Set TypingSpeed 45ms

Type "apex scan --dry-run"
Sleep 500ms
Enter
Sleep 3s

Type "apex stats"
Sleep 500ms
Enter
Sleep 2s

Type "apex list --high-yield"
Sleep 500ms
Enter
Sleep 2s

Type "apex probe --url 'https://boards.greenhouse.io/gitlab/jobs/12345'"
Sleep 500ms
Enter
Sleep 3s

# Fund holdings wake-up (runs from the Windows task in routine/wake-task.xml).
# Windows wakes the computer for this task at 7:57am and 7:57pm, Monday to Friday.
#  1. Asks Windows not to go back to sleep for the next 25 minutes, so the
#     Chrome add-on has time to do its 8am / 8pm run (about 2 minutes).
#  2. Starts Chrome in the background if it isn't running (no window opens;
#     the add-on opens a minimized one for its run and closes it after).
#  3. After 25 minutes, lets Windows sleep again as usual.
# Nothing else: no files are read or changed.
Add-Type -Namespace FundTracker -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint flags);'
[FundTracker.Power]::SetThreadExecutionState(0x80000001) | Out-Null   # stay awake
if (-not (Get-Process chrome -ErrorAction SilentlyContinue)) {
    Start-Process chrome.exe -ArgumentList '--no-startup-window'
}
Start-Sleep -Seconds 1500
[FundTracker.Power]::SetThreadExecutionState(0x80000000) | Out-Null   # back to normal

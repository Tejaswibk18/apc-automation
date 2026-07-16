
Updated May 07

2

Share

1. AFC User Guide

By Tang, Kefeng

1 min

Listen

701

thumbs up
2
Lock/Unlock Attachments
INSTALLATION

Requirements: No dependencies

Supported Operating System: Windows, WinPE, Linux, UEFI Shell

    Download the toolkit locally and unzip it, then users could run the tool directly.

    Refer to 2. AFC Release History to obtain the AFC tool package.

    Note that AFC tool can only work with the BIOS that with AFC module

USAGE

    The AFC executive file under different OS has different name, below pic lists the executive file under different OS.

    This user guide is divided into three usage sections to clarify how to use the AFC executive file.

    These three usage sections are fw_config.exe Usage, Afc.exe Usage, AfcGUI.exe Usage, these sections are started with "=============" in this confluence page.

    Below table lists each executive file usage section according to different OS, pls find the correct usage section to read.

Operating System

Executive File Usage Section

Remark

Windows/WinPE

fw_config.exe: refer to fw_config.exe Usage

Afc.exe:           refer to Afc.exe Usage

AfcGUI.exe:     refer to AfcGUI.exe Usage

fw_config.exe and Afc.exe can change BIOS options both, fw_config.exe has similar commands as BCT, suggest that using fw_config.exe directly.

AfcGUI.exe is AFC application GUI, user can change BIOS options without using command line.

Linux

fw_config:       refer to fw_config.exe Usage

Afc:                 refer to Afc.exe Usage

fw_config and Afc can change BIOS options both, fw_config has similar commands as BCT, suggest that using fw_config directly.

UEFI Shell

Afc.efi:            refer to Afc.exe Usage

    ======================== fw_config.exe Usage =============================
          Note that fw_config is not supported under UEFI Shell, It can be used under Windows, WinPE, Linux only.

    The steps to modify one BIOS options will be clarified. Even though this is a Windows use case, the step under Linux is similar.

    1. Assume that AFC tool was unzipped in folder “D:\ AFC”

    2. Using a command prompt started by run as administrator and issue command “fw_config.exe -p”, which will generate the file “bios_options_dumped.xml” file in folder “D:\ AFC”.

    3. The following part is picked from generated file “bios_options_dumped.xml” content.

    <question name="Core Watchdog Timer Enable" type="oneof" size="0x00000001" varid="0x5000" varoffset="0x0023" cmd_name="AMDCBS.CPUCommonOptions.CoreWatchdog.CoreWatchdogTimerEnable"></question>

    <help>Enable or disable CPU Watchdog Timer</help>

    

    

    

    <current>Disabled</current>

    

    4. To set above “Core Watchdog Timer Enable” setting to the option “Auto”, the AFC tool command should be

    fw_config.exe -m AMDCBS.CPUCommonOptions.CoreWatchdog.CoreWatchdogTimerEnable =0x3

    AMDCBS.CPUCommonOptions.CoreWatchdog.CoreWatchdogTimerEnable is the cmd_name,

    and 0x03 is option “Auto” corresponding value.

    These two string are both marked with red color in step 3 for your reference.

    Extra zero in the value to be set can be deleted, and the AFC recognizes it,

    For example, this command sample is using 0x3 not 0x03, both 0x3 and 0x03 is OK.

    5. Issue the command that combined in step4, note that run as administrator

    fw_config.exe -m AMDCBS.CPUCommonOptions.CoreWatchdog.CoreWatchdogTimerEnable=0x3

    (Don't miss "-m" argument when you input the command)

    6. Check AFC exit code. An exit code equal to 0 indicates success, while the other values indicate failure.

    Below printing information should be observed if command is successful.

    the modified BIOS options are applied, pls reboot system to make it take effect!

    7. Reboot the SUT for settings to take effect.

    8. Check if the settings take effect

One way is to enter the BIOS set up screen to check, another way is issue command “fw_config.exe -p” to check its output

    Below are fw_config.exe  command examples
          NOTE: THE TOOL MUST BE RUN AS ADMINISTRATOR/ ROOT

Print current settings to screen

    fw_config.exe -p                          (Windows)

    sudo fw_config -p                       (Linux)

Print current settings to a txt file

    fw_config.exe -p >output.txt 2>&1     (Windows)

    sudo fw_config -p >output.txt 2>&1   (Linux)

dump options to console via json

    fw_config.exe  -j output.json -p        (Windows)

    sudo fw_config  -j output.json -p    (Linux)

change an option via hex value

Windows:

fw_config.exe -m AMDPBS.AMDPBSOption.SpecialDisplayFeatures=0x4

Linux:

sudo fw_config -m AMDPBS.AMDPBSOption.SpecialDisplayFeatures=0x4

change an option via decimal value

Windows:

fw_config.exe -m AMDPBS.AMDPBSOption.SpecialDisplayFeatures=4

Linux:

sudo fw_config -m AMDPBS.AMDPBSOption.SpecialDisplayFeatures=4

change multiple options per time

Windows:

 fw_config.exe -m AMDPBS.AMDPBSOption.SpecialDisplayFeatures=0x4  AMDPBS.AMDPBSOption.NonEvalDiscreteGPUSupport=1

 Linux:

  sudo fw_config -m AMDPBS.AMDPBSOption.SpecialDisplayFeatures=0x4  AMDPBS.AMDPBSOption.NonEvalDiscreteGPUSupport=1

change multiple options in a file

fw_config.exe -f options.txt        (Windows)

sudo fw_config -f options.txt     (Linux)

the options.txt file that feeds tool lists the BIOS option and its value to be set, Note that the options.txt file only list the options that you want to change, don't put the unrelated options in it.

pls refer to below options.txt sample

options.txt
16 May 2025, 09:06 AM

Restore BIOS setting to VFR default value

fw_config.exe -r      (Windows)

sudo fw_config -r     (Linux)

print tool version

fw_config.exe -v        (Windows)

sudo fw_config -v     (Linux)

   fw_config.exe Notes
On Linux, the tool must be run with root privileges.

On Windows, the tool must be run with Administrator privileges

Rebooting the SUT is a must to make sure settings take effect.

Before rebooting, changes are not queued or accumulated. If you run multiple modification commands (for example, multiple -m operations) in the same boot session, only the last command will be applied after the next reboot; all earlier modification commands will be overwritten. To apply multiple changes, either combine them into a single command (see the examples above).

Example (only the second command takes effect after reboot):
fw_config.exe -m BIOS.OptionA=1
fw_config.exe -m BIOS.OptionB=0

I want to complete this task now as of now I installed all the 3 versions like win, lin, uefishell and unzipped those files into there respective folders so what i should do next?

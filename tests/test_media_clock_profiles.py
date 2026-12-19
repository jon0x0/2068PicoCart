"""Compile/test startup selection for every supported profile and safe fallback."""
import subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];out=ROOT/'build/picocart-clock-profiles/tests';(out/'hardware').mkdir(parents=True,exist_ok=True)
(out/'hardware/vreg.h').write_text('/* declarations in harness */\n')
source=r'''
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
typedef unsigned uint;
#define PIN_MENU 45
#define clk_sys 0
#define VREG_VOLTAGE_1_10 11
#define VREG_VOLTAGE_1_15 12
#define VREG_VOLTAGE_1_20 13
static bool released,valid,success,wrong_hz;static unsigned hz,voltage,checks,sets;
static void sleep_us(unsigned n){assert(n==100);}
static void sleep_ms(unsigned n){assert(n==1&&voltage==PICOCART_EXPECT_VREG);}
static bool gpio_get(unsigned p){assert(p==45);return released;}
static bool check_sys_clock_khz(unsigned n,uint*v,uint*p,uint*q){assert(n==PICOCART_OVERCLOCK_KHZ);checks++;*v=1200000000;*p=3;*q=2;return valid;}
static void vreg_set_voltage(unsigned n){voltage=n;}
static unsigned vreg_get_voltage(void){return voltage;}
static bool set_sys_clock_khz(unsigned n,bool required){sets++;if(n==150000){assert(required);hz=150000000;return true;}assert(n==PICOCART_OVERCLOCK_KHZ&&!required&&voltage==PICOCART_EXPECT_VREG);if(success)hz=wrong_hz?198000000:n*1000;return success;}
static unsigned clock_get_hz(unsigned n){assert(!n);return hz;}
#include "../../../firmware/romemu/picocart_clock_profiles.h"
static void reset(void){released=valid=success=true;wrong_hz=false;hz=150000000;voltage=11;checks=sets=0;picocart_overclock_running=false;}
int main(void){
 reset();picocart_clock_startup();assert(hz==PICOCART_OVERCLOCK_KHZ*1000&&voltage==PICOCART_EXPECT_VREG);picocart_clock_report();
#if PICOCART_OVERCLOCK_KHZ>150000
 assert(picocart_overclock_running);
 reset();released=false;picocart_clock_startup();assert(hz==PICOCART_OVERCLOCK_KHZ*1000&&voltage==PICOCART_EXPECT_VREG&&sets==1&&checks==1&&picocart_overclock_running);
 reset();valid=false;picocart_clock_startup();assert(hz==150000000&&voltage==11&&!sets&&!picocart_overclock_running);
 reset();success=false;picocart_clock_startup();assert(hz==150000000&&voltage==11&&sets==1&&!picocart_overclock_running);
 reset();wrong_hz=true;picocart_clock_startup();assert(hz==150000000&&voltage==11&&sets==2&&!picocart_overclock_running);
#else
 assert(!picocart_overclock_running&&!sets&&!checks);
#endif
 puts("profile startup, MENU-held fast boot, PLL failure and wrong-clock recovery: PASS");
}
'''
(out/'profile.c').write_bytes(source.encode())
for mhz,voltage in [(150,11),(200,12),(252,13),(300,13)]:
 exe=out/f'profile-{mhz}.exe'
 subprocess.run(['gcc','-std=c11','-Wall','-Wextra',f'-DPICOCART_OVERCLOCK_KHZ={mhz*1000}',f'-DPICOCART_EXPECT_VREG={voltage}','-I'+str(out),str(out/'profile.c'),'-o',str(exe)],cwd=ROOT,check=True)
 subprocess.run([str(exe)],cwd=ROOT,check=True)
bad=subprocess.run(['gcc','-std=c11','-DPICOCART_OVERCLOCK_KHZ=201000','-DPICOCART_EXPECT_VREG=12','-I'+str(out),'-c',str(out/'profile.c'),'-o',str(out/'unsupported.o')],cwd=ROOT,capture_output=True,text=True)
assert bad.returncode and 'Unsupported PicoCart clock profile' in bad.stderr
print('Unsupported clock rejected at compilation: PASS')

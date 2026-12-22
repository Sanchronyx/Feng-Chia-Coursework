from discord.ext import commands
import datetime as dt
import asyncio

class timerProps:
    def __init__(self, isOccupied: bool, isWork: bool, status: str):
        self.isOccupied = isOccupied
        self.isWork = isWork
        self.status = status

class Timer:
    def __init__(self) -> None:
        self.__workTime: int = 1
        self.__restTime: int = 1 
        self.__isOccupied: bool = False
        self.__isWork: bool = False
        self.__startTime: dt.datetime = dt.datetime.now()

    def getWorkTime(self) -> int:
        return self.__workTime

    def getRestTime(self) -> int:
        return self.__restTime

    async def getStatus(self)-> timerProps:
        currentTime = dt.datetime.now()
        self.__status = abs(currentTime - self.__startTime)
        total_seconds = self.__status.total_seconds()
        minutes = int(total_seconds // 60)
        seconds = int(total_seconds % 60)
        self.__status = f"{minutes:02}:{seconds:02}"
        print(self.__status)
        return timerProps(isOccupied=self.__isOccupied, isWork=self.__isWork, status=self.__status)

    async def startTimer(self)-> None:
        self.__startTime = dt.datetime.now()
        self.__isOccupied = True
        self.__isWork = True
        await asyncio.sleep(self.__workTime * 60)


    async def breakTime(self)-> None:
        self.__isWork = False
        await asyncio.sleep(self.__restTime * 60)

    def initOccupied(self):
        self.__isOccupied = False
    
    def getOccupied(self):
        return self.__isOccupied

    def endTimer(self) -> None:
        self.__isOccupied = False

    def setTimer(self, workTime: int, restTime: int):
        self.__workTime = workTime
        self.__restTime = restTime


MyTimer = Timer()


class PomiTimer(commands.Cog):
    
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
    
    @commands.command(name='pomi_help')
    async def print_instructions(self, ctx):
        print("Explaining Bot Functions\n")
        await ctx.send(f"```css\n[ Pomodoro Bot Instructions (ENGLISH) ]\n"
                       f"Initialization Command: !pomi_setup [Study Time] : [Rest Time]\n"
                       f"Example: !pomi_setup 45 10\n"
                       f"Start Timer Command: !pomi_start \n"
                       f"Termination Command: !pomi_stop\n"
                       f"Check Time Command: !pomi_check\n\n"
                       f"[ 番茄鐘機器説明 【中文】]\n"
                       f"執行指令： !pomi_setup [工作時間] : [休息時間]\n"
                       f"舉例：!pomi_setup 45 10\n"
                       f"開始時間的指令： !pomi_start\n"
                       f"結束指令: !pomi_stop\n"
                       f"檢查時間指令：!pomi_check"
                       f"```")

    ##################################################################################################
        
    @commands.command(name='pomi_start')
    async def start_timer(self, ctx):
        WORK_TIME = MyTimer.getWorkTime()
        REST_TIME = MyTimer.getRestTime()
        if MyTimer.getOccupied():
            await ctx.send(f"```css\n"
                f"A session is already in session! Don't get distracted!\n"
                f"周期已經開始了！加油！"
                f"```")
            return
        try: # Start Timer
            await ctx.channel.send(f"{ctx.author.mention}```css\n"
                    f"Session has begun! Work for {WORK_TIME} minutes!\n"
                    f"已經開始了！工作 {WORK_TIME} 分鐘！\n"
                    f"Work Time: {WORK_TIME} minutes || Rest Time: {REST_TIME}\n"
                    f"```")
            await MyTimer.startTimer()

        except Exception as err:
            await ctx.send(f"```css\n"
                f"Failed to start the timer\n"
                f"啟動失敗\n"
                f"```")
            print(err)

        try: # Break Time
            if MyTimer.getOccupied() == False:
                return
            await ctx.channel.send(f"{ctx.author.mention}```css\n"
                    f"Take a break for {REST_TIME} minutes\n"
                    f"休息 {REST_TIME} 分鐘\n"
                    f"```")
            await MyTimer.breakTime()
            
        except Exception as err:
            print(err)
            await ctx.channel.send("Failed to take a break.")

        if MyTimer.getOccupied() == False:
            return
        
        await ctx.send(f"```css\n"
                f"Congratulations! You've completed a session!\n"
                f"恭喜！完成了一個周期！"
                f"```")
        MyTimer.initOccupied()

    ##################################################################################################

    @commands.command(name='pomi_check')
    async def check_timer(self, ctx):
        try:
            response = await MyTimer.getStatus()
            print("isOccupied: ", response.isOccupied, "isWork: ", response.isWork, "status: ", response.status)

            if response.isOccupied == False:
                await ctx.send(f"```css\n"
                    f"There aren't any sessions currently!\n"
                    f"目前沒有人開始動手！\n"
                    "```")
            else:
                await ctx.send(f"```css\n"
                        f"{'Work' if response.isWork else 'Rest'} Time Remaining: {response.status}"
                        f"```")
                
        except Exception as err:
            print(err)
            await ctx.send('Failed to use check method.')


    ##################################################################################################

    @commands.command(name='pomi_stop')
    async def stop_timer(self, ctx):
        print("Ending Session\n")
        await ctx.send(f"```css\n"
                       f"Session has been terminated!\n"
                       f"這個周期被强迫結束！可惜了！加油！\n"
                       f"```")
        
        MyTimer.endTimer()

    ##################################################################################################

    @commands.command(name='pomi_setup')
    async def setup_timer(self, ctx, workTime: int, restTime: int):
        MyTimer.setTimer(workTime=workTime, restTime=restTime)
        WORK_TIME = MyTimer.getWorkTime()
        REST_TIME = MyTimer.getRestTime()
        await ctx.send(f"```css\n"
                       f"Setup Successful\n"
                       f"設定成功\n"
                       f"Work Time: {WORK_TIME} minutes || Rest Time: {REST_TIME}\n"
                       f"```")

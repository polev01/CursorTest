from appium import webdriver
from appium.options.windows import WindowsOptions

options = WindowsOptions()
options.app = r"D:\workbench.exe"   # путь к вашему приложению
options.platform_name = "Windows"
options.device_name = "WindowsPC"

driver = webdriver.Remote(
    command_executor="http://127.0.0.1:4723",
    options=options
)

print("Приложение запущено!")

driver.quit()

import static com.kms.katalon.core.checkpoint.CheckpointFactory.findCheckpoint
import static com.kms.katalon.core.testcase.TestCaseFactory.findTestCase
import static com.kms.katalon.core.testdata.TestDataFactory.findTestData
import static com.kms.katalon.core.testobject.ObjectRepository.findTestObject
import static com.kms.katalon.core.testobject.ObjectRepository.findWindowsObject
import com.kms.katalon.core.checkpoint.Checkpoint as Checkpoint
import com.kms.katalon.core.cucumber.keyword.CucumberBuiltinKeywords as CucumberKW
import com.kms.katalon.core.mobile.keyword.MobileBuiltInKeywords as Mobile
import com.kms.katalon.core.model.FailureHandling as FailureHandling
import com.kms.katalon.core.testcase.TestCase as TestCase
import com.kms.katalon.core.testdata.TestData as TestData
import com.kms.katalon.core.testng.keyword.TestNGBuiltinKeywords as TestNGKW
import com.kms.katalon.core.testobject.TestObject as TestObject
import com.kms.katalon.core.webservice.keyword.WSBuiltInKeywords as WS
import com.kms.katalon.core.webui.keyword.WebUiBuiltInKeywords as WebUI
import com.kms.katalon.core.windows.keyword.WindowsBuiltinKeywords as Windows
import internal.GlobalVariable as GlobalVariable
import org.openqa.selenium.Keys as Keys

String title = CustomKeywords.'TaskKeywords.uniqueTitle'('Edit')
String updated = title + ' updated'
CustomKeywords.'TaskKeywords.openLoginPage'()
CustomKeywords.'TaskKeywords.login'(GlobalVariable.username, GlobalVariable.password)
CustomKeywords.'TaskKeywords.addTask'(title)
WebUI.click(CustomKeywords.'TaskKeywords.taskControl'(title, 'edit-task-button'))
WebUI.waitForElementVisible(CustomKeywords.'TaskKeywords.taskControl'(title, 'edit-task-input'), 10)
WebUI.setText(CustomKeywords.'TaskKeywords.taskControl'(title, 'edit-task-input'), updated)
WebUI.click(CustomKeywords.'TaskKeywords.taskControl'(title, 'save-task-button'))
WebUI.waitForElementVisible(CustomKeywords.'TaskKeywords.taskItem'(updated), 10)
WebUI.verifyElementNotPresent(CustomKeywords.'TaskKeywords.taskItem'(title), 5)
CustomKeywords.'TaskKeywords.deleteTask'(updated)
WebUI.closeBrowser()

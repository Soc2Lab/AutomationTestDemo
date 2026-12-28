import com.kms.katalon.core.testobject.ConditionType
import com.kms.katalon.core.testobject.TestObject
import com.kms.katalon.core.webui.keyword.WebUiBuiltInKeywords as WebUI
import static com.kms.katalon.core.testobject.ObjectRepository.findTestObject
import internal.GlobalVariable

class TaskKeywords {

	TestObject makeObject(String xpath) {
		TestObject to = new TestObject('DynamicObject-' + Math.abs(xpath.hashCode()))
		to.addProperty('xpath', ConditionType.EQUALS, xpath)
		return to
	}

	TestObject taskItem(String title) {
		return makeObject("//*[@data-testid='task-item'][.//*[@data-testid='task-title' and normalize-space()='${title}']]")
	}

	TestObject taskControl(String title, String testId) {
		return makeObject("//*[@data-testid='task-item'][.//*[@data-testid='task-title' and normalize-space()='${title}']]//*[@data-testid='${testId}']")
	}

	TestObject editTaskControl(String testId) {
		return makeObject("//*[@data-testid='task-item'][.//*[@data-testid='edit-task-input']]//*[@data-testid='${testId}']")
	}

	String uniqueTitle(String prefix) {
		return "${prefix} ${System.currentTimeMillis()}"
	}

	void openLoginPage() {
		WebUI.openBrowser('')
		WebUI.navigateToUrl(GlobalVariable.baseUrl + '/login')
		WebUI.waitForElementVisible(findTestObject('Page_Login/input_Username'), 10)
	}

	void login(String username, String password) {
		WebUI.setText(findTestObject('Page_Login/input_Username'), username)
		WebUI.setText(findTestObject('Page_Login/input_Password'), password)
		WebUI.click(findTestObject('Page_Login/button_Login'))
		WebUI.waitForElementVisible(findTestObject('Page_Tasks/button_Logout'), 10)
	}

	void addTask(String title) {
		WebUI.setText(findTestObject('Page_Tasks/input_NewTask'), title)
		WebUI.click(findTestObject('Page_Tasks/button_AddTask'))
		WebUI.waitForElementVisible(taskItem(title), 10)
	}

	void deleteTask(String title) {
		WebUI.click(taskControl(title, 'delete-task-button'))
		WebUI.waitForElementNotPresent(taskItem(title), 10)
	}
}

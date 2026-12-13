import os
import time

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

APP = os.environ.get("APP_URL", "http://127.0.0.1:5000").rstrip("/")


@pytest.fixture(scope="session")
def driver():
    options = Options()
    options.binary_location = os.environ.get("CHROME_BIN", "/usr/local/bin/chrome")
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1280,900")
    service = Service(os.environ.get("CHROMEDRIVER", "/usr/local/bin/chromedriver"))
    browser = webdriver.Chrome(service=service, options=options)
    browser.set_page_load_timeout(30)
    yield browser
    browser.quit()


def wait(driver):
    return WebDriverWait(driver, 15)


def open_notes(driver):
    driver.get(APP + "/notes")
    wait(driver).until(EC.presence_of_element_located((By.ID, "notes-heading")))


def test_home_title(driver):
    driver.get(APP + "/")
    wait(driver).until(EC.presence_of_element_located((By.ID, "app-title")))
    assert "SP22-BCS-108 Notes" in driver.title
    assert driver.find_element(By.ID, "app-title").text == "SP22-BCS-108 Notes"


def test_registration_from_database(driver):
    driver.get(APP + "/")
    text = wait(driver).until(EC.presence_of_element_located((By.ID, "registration"))).text
    assert "SP22-BCS-108" in text


def test_student_name_from_database(driver):
    driver.get(APP + "/")
    text = wait(driver).until(EC.presence_of_element_located((By.ID, "student-name"))).text
    assert "Abidurahman shinwari" in text


def test_page_says_data_comes_from_mysql(driver):
    driver.get(APP + "/")
    text = wait(driver).until(EC.presence_of_element_located((By.ID, "db-source"))).text
    assert "MySQL" in text


def test_footer_shows_registration(driver):
    driver.get(APP + "/")
    footer = wait(driver).until(EC.presence_of_element_located((By.ID, "site-footer"))).text
    assert footer == "SP22-BCS-108"


def test_home_link_opens_notes(driver):
    driver.get(APP + "/")
    wait(driver).until(EC.element_to_be_clickable((By.ID, "open-notes"))).click()
    wait(driver).until(EC.presence_of_element_located((By.ID, "notes-heading")))
    assert driver.current_url.rstrip("/").endswith("/notes")


def test_nav_about_link(driver):
    driver.get(APP + "/")
    wait(driver).until(EC.element_to_be_clickable((By.ID, "nav-about"))).click()
    heading = wait(driver).until(EC.presence_of_element_located((By.ID, "about-heading")))
    assert heading.text == "About this application"


def test_about_page_mentions_headless_chrome(driver):
    driver.get(APP + "/about")
    text = wait(driver).until(EC.presence_of_element_located((By.ID, "about-text"))).text
    assert "headless Chrome" in text


def test_about_nav_returns_home(driver):
    driver.get(APP + "/about")
    wait(driver).until(EC.element_to_be_clickable((By.ID, "nav-home"))).click()
    wait(driver).until(EC.presence_of_element_located((By.ID, "home-intro")))
    assert driver.find_element(By.ID, "home-intro").text.startswith("Campus notes")


def test_seed_welcome_note_is_listed(driver):
    open_notes(driver)
    titles = [item.text for item in driver.find_elements(By.CLASS_NAME, "note-title")]
    assert "Welcome note" in titles


def test_seed_selenium_note_is_listed(driver):
    open_notes(driver)
    bodies = [item.text for item in driver.find_elements(By.CLASS_NAME, "note-body")]
    assert any("Headless Chrome" in body for body in bodies)


def test_note_count_includes_seed_rows(driver):
    open_notes(driver)
    count = driver.find_element(By.ID, "note-count").text
    shown = int(count.split(":")[-1].strip())
    assert shown >= 2


def test_add_note_form_is_present(driver):
    open_notes(driver)
    assert driver.find_element(By.ID, "add-note").tag_name == "form"
    assert driver.find_element(By.ID, "note-title").get_attribute("name") == "title"
    assert driver.find_element(By.ID, "save-note").text == "Save note"


def test_empty_title_shows_validation(driver):
    open_notes(driver)
    driver.find_element(By.ID, "note-title").clear()
    driver.find_element(By.ID, "note-body").clear()
    driver.find_element(By.ID, "note-body").send_keys("Body without a title")
    driver.find_element(By.ID, "save-note").click()
    error = wait(driver).until(EC.presence_of_element_located((By.ID, "validation-error")))
    assert "required" in error.text


def test_empty_body_shows_validation(driver):
    open_notes(driver)
    driver.find_element(By.ID, "note-title").clear()
    driver.find_element(By.ID, "note-title").send_keys("Title without a body")
    driver.find_element(By.ID, "note-body").clear()
    driver.find_element(By.ID, "save-note").click()
    error = wait(driver).until(EC.presence_of_element_located((By.ID, "validation-error")))
    assert "required" in error.text


def test_add_note_appears_in_the_list(driver):
    open_notes(driver)
    title = f"Added note {int(time.time())}"
    driver.find_element(By.ID, "note-title").send_keys(title)
    driver.find_element(By.ID, "note-body").send_keys("Created by Selenium.")
    driver.find_element(By.ID, "save-note").click()
    wait(driver).until(EC.text_to_be_present_in_element((By.ID, "flash"), "Note saved."))
    titles = [item.text for item in driver.find_elements(By.CLASS_NAME, "note-title")]
    assert title in titles


def test_search_finds_welcome_note(driver):
    driver.get(APP + "/notes?q=Welcome")
    wait(driver).until(EC.presence_of_element_located((By.ID, "note-list")))
    titles = [item.text for item in driver.find_elements(By.CLASS_NAME, "note-title")]
    assert titles == ["Welcome note"]
    assert driver.find_element(By.ID, "search").get_attribute("value") == "Welcome"


def test_search_with_no_match_shows_empty_state(driver):
    driver.get(APP + "/notes?q=zzzz-no-such-note")
    empty = wait(driver).until(EC.presence_of_element_located((By.ID, "empty-state")))
    assert "No notes" in empty.text
    assert driver.find_elements(By.CLASS_NAME, "note") == []


def test_delete_removes_a_note(driver):
    open_notes(driver)
    title = f"Delete me {int(time.time())}"
    driver.find_element(By.ID, "note-title").send_keys(title)
    driver.find_element(By.ID, "note-body").send_keys("This note will be deleted.")
    driver.find_element(By.ID, "save-note").click()
    wait(driver).until(EC.text_to_be_present_in_element((By.ID, "flash"), "Note saved."))
    note = None
    for item in driver.find_elements(By.CLASS_NAME, "note"):
        if item.find_element(By.CLASS_NAME, "note-title").text == title:
            note = item
            break
    assert note is not None
    note.find_element(By.CLASS_NAME, "delete-note").click()
    wait(driver).until(EC.text_to_be_present_in_element((By.ID, "flash"), "Note deleted."))
    titles = [item.text for item in driver.find_elements(By.CLASS_NAME, "note-title")]
    assert title not in titles

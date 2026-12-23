"""Run inside the portal image. Write JUnit XML to stdout and test logs to stderr."""
import sys
import unittest
import xml.etree.ElementTree as ET

mode = sys.argv[1]
suite = ET.Element("testsuite", name="portal." + mode)

class Results(unittest.TextTestResult):
    def startTest(self, test):
        super().startTest(test)
        name, _, method = test.id().rpartition(".")
        self.case = ET.SubElement(suite, "testcase", classname=mode + "." + name, name=method)

    def addFailure(self, test, err):
        super().addFailure(test, err)
        ET.SubElement(self.case, "failure", message=str(err[1])).text = self.failures[-1][1]

    def addError(self, test, err):
        super().addError(test, err)
        ET.SubElement(self.case, "error", message=str(err[1])).text = self.errors[-1][1]

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        ET.SubElement(self.case, "skipped", message=reason)

tests = unittest.defaultTestLoader.loadTestsFromName("test_portal")
result = unittest.TextTestRunner(verbosity=2, resultclass=Results).run(tests)
suite.attrib.update(tests=str(result.testsRun), failures=str(len(result.failures)),
                    errors=str(len(result.errors)), skipped=str(len(result.skipped)))
ET.ElementTree(suite).write(sys.stdout.buffer, encoding="utf-8", xml_declaration=True)
sys.exit(0 if result.wasSuccessful() and result.testsRun >= 3 and not result.skipped else 1)

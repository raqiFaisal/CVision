import unittest
from profile_fields import separate,organize

class ProfileTests(unittest.TestCase):
    def test_links(self):
        text="name@example.com\nGitHub: github.com/test\nhttps://github.com/test/\nlinkedin.com/in/test\nNode.js"
        body,links=separate(text)
        self.assertEqual(body,"name@example.com\nNode.js")
        self.assertEqual(len(links),2)
        self.assertEqual(links[1],"https://linkedin.com/in/test")

    def test_skills(self):
        text="github.com/test\nPython, python، Git\nالتفكير النقدي\nالتفكير النقدي"
        r=organize(dict(info={"المهارات":text},extracted_text=text,categories={"لغات البرمجة":["Python"],"الأدوات":["Git"]}),False)
        self.assertNotIn("المهارات",r["info"])
        self.assertEqual(r["categories"]["المهارات الشخصية"],["التفكير النقدي"])
        self.assertEqual(len(r["categories"]),3)

    def test_generic(self):
        text="Python, Research\nhttps://portfolio.example/work"
        r=organize(dict(info={"Skills":text},extracted_text=text,categories={"Extracted skills":["python","Research"]}),True)
        self.assertEqual(len(r["links"]),1)
        self.assertEqual(len(r["categories"]),2)

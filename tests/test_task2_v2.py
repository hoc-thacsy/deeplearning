import unittest
from src.grading.evidence import features
from src.grading.task2_v2 import classify, fixed_file


class Task2Checks(unittest.TestCase):
    def tags(self,code,kind="arm",tests=("ok",),warnings=(),review=0):
        row=features(code,{"kind":kind,"tests":list(tests),"compile":True},[0]*7)
        row["review"]=review
        return classify(code,row,warnings)

    def test_csv_literal_in_test_main_only(self):
        self.assertFalse(fixed_file('int main(){ifstream test("demo.csv");}'))
        self.assertTrue(fixed_file('void load(){ifstream in("file.csv");}'))
        self.assertTrue(fixed_file('void read(){fin.open("filename");}'))
        self.assertFalse(fixed_file('void read(){fin.open(filename);}'))

    def test_format(self):
        self.assertIn(2,self.tags('int main(){cout<<" True";}'))
        self.assertNotIn(2,self.tags('int main(){cout<<"True";}'))

    def test_blank_is_not_commented(self):
        self.assertNotIn(10,self.tags(''))
        self.assertIn(10,self.tags('// int main(){}'))

    def test_compiler(self):
        self.assertIn(5,self.tags('int main(){}',warnings=['array-bounds']))
        self.assertNotIn(10,self.tags('int main(){}',warnings=['unused-variable']))

    def test_name_loop_vote_alone_is_insufficient(self):
        self.assertNotIn(4,self.tags('int main(){for(int i=0;i<n;i++) f(i);}',
                                     'name',('wrong','ok'),review=4))

    def test_not_capped(self):
        tags=self.tags("int main(){while(true){}}","uniq",("case","time","crash"))
        self.assertTrue({2,3,4,5}<=tags)

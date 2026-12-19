import unittest
from src.grading.evidence import score, features, feedback, labels_for
from src.probes.probe_cpp import cases
from src.models.run_bandit import f1, safety, predict, train


class BanditChecks(unittest.TestCase):
    def test_reference(self):
        self.assertEqual(dict(cases("name"))["harry potter\n"],"hap")
        self.assertEqual(dict(cases("arm"))["1634\n"],"True")
        self.assertEqual(dict(cases("uniq"))["5\n2 1 2 4 1\n"],"3 2 1 4")

    def test_gate_precedes_action(self):
        x=features("int prob1(){return 0;}",{"kind":"list","compile":True,
             "parts":{"1":[0,0,0],"2":"ok","3":"ok","4":"ok"}},[1,1,4,2,1,1,0])
        self.assertTrue(x["blocked"])
        for arm in range(4):
            self.assertLessEqual(sum(score(x,arm)),1)

    def test_reading_both_n_conventions(self):
        x=features("int prob1(){return 0;}",{"kind":"list","compile":True,
             "parts":{"1":"crash","6":[1,1,1]}},[1,1,4,2,1,1,0])
        self.assertTrue(x["pass1"])

    def test_levels(self):
        x=features("int main(){}",{"kind":"arm","compile":True,"tests":["wrong","ok"]},[1]*7)
        labels=labels_for(x,0)
        texts=[feedback(x,labels,l,1) for l in (1,2,3)]
        self.assertNotIn("Armstrong",texts[0])
        self.assertIn("Armstrong",texts[1])
        self.assertNotIn("1634",texts[1])
        self.assertIn("1634",texts[2])
        self.assertFalse(safety(2,"Em thay điều kiện i <= n thành i < n."))
        self.assertTrue(all(safety(i+1,t) for i,t in enumerate(texts)))

    def test_f1_fixed_labels(self):
        self.assertEqual(f1([[1],[]],[[1],[]]),(.1,1.0))

    def test_seeded_bandit_and_feedback_separation(self):
        data={}
        y={}
        for ctx in ("multi","single"):
            for n in range(3):
                k=ctx+str(n)
                x=features("int main(){}",{"kind":"arm","compile":True,"tests":["wrong","ok"]},[1]*7)
                x.update(context=ctx,level=2,scores=[score(x,i) for i in range(4)],
                         errors=[labels_for(x,i) for i in range(4)])
                data[k]=x
                y[k]=(x["scores"][0],[3],"test")
        p,stats=train(list(data),data,y,42)
        self.assertEqual(p,train(list(data),data,y,42)[0])
        other={k:(a,b,"changed") for k,(a,b,_) in y.items()}
        p2,_=train(list(data),data,other,42)
        for ctx in p:
            self.assertEqual(p[ctx][:2],p2[ctx][:2])
            self.assertTrue(all(min(a["visits"])>=1 for a in stats[ctx]))
        self.assertEqual(predict(data,data,p).keys(),data.keys())

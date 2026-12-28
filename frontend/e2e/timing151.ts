import type {Reporter, TestCase, TestResult, TestStep} from "@playwright/test/reporter";
import {appendFileSync} from "node:fs";
import {basename} from "node:path";

export default class Timing implements Reporter {
  private write(value:object){
    if(process.env.DAW_PC_TIMING)
      appendFileSync(process.env.DAW_PC_TIMING,JSON.stringify(value)+"\n");
  }
  onStepEnd(_test:TestCase,_result:TestResult,step:TestStep){
    if(step.category==="fixture"&&/\bbrowser\b/.test(step.title))this.write({browserFixtureMs:step.duration});
  }
  onTestEnd(test:TestCase,result:TestResult){
    this.write({spec:basename(test.location.file),id:test.id,ms:result.duration,status:result.status,retry:result.retry});
  }
}

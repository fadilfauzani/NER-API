import os
import logging
from datasets import Dataset, NamedSplit
from transformers import pipeline
import gdown
import zipfile
from transformers import AutoTokenizer
from dataclasses import dataclass
import numpy as np
import pandas as pd
from transformers.pipelines.pt_utils import KeyDataset

MODEL_PATH='indobertModel'
MODEL_LINK='https://drive.google.com/file/d/12VzrDZBhMZQsbyC4_I04sbqadtymPmh-/view?usp=sharing'
MODEL_NAME = 'checkpoint-1568'
MODEL_ZIP_NAME = f"{MODEL_NAME}.zip"

@dataclass
class NerResult:
    name: str
    type: str
    begin_offset: int
    length: int

    def to_dict(self) -> dict:
        return {
                'name': self.name,
                'type': self.type,
                'begin_offset': self.begin_offset,
                'length': self.length
            }


@dataclass
class NerRawResult:
    entity_group: str
    score: np.float32
    word: str
    start: int
    end: int


    def to_NerResult(self, sentences) -> NerResult:
        logging.info((sentences,self))
        t = self.entity_group
        n = sentences[self.start : self.end]
        b = self.start
        l = self.end - self.start

        return NerResult(
                name=n,
                type=t,
                begin_offset=b,
                length=l
                )



class NerModel:
    def __init__(self):
        logging.info(self.__check_model_exist())
        if not self.__check_model_exist():
            logging.info("Model Doesn't Exist. Downloading...'")
            gdown.download(MODEL_LINK, MODEL_ZIP_NAME,quiet=False,fuzzy=True)            
        elif not self.__check_model_checkpoint_exist():
            with zipfile.ZipFile(MODEL_ZIP_NAME) as z:
                z.extractall('.')
        else:
            logging.info('Model Exist')
        self.tokenizer = AutoTokenizer.from_pretrained("indolem/indobert-base-uncased", model_max_length=512)


        self.pipe = pipeline('token-classification', os.path.join(MODEL_PATH, MODEL_NAME), aggregation_strategy="simple", tokenizer=self.tokenizer)
         


        #! TODO: somehow find a good way to split input before going into transformer if Token Size >= 512 besides naively checking token size one by one

    def One(self, input: str):
        return [self.__post_process(x, input) for x in self.pipe(input)]

    def Batch(self, inputs: list[str]):
        logging.info('BATCH')
        df = pd.DataFrame(inputs)
        dataset = Dataset.from_pandas(df.rename(columns={0: "train"}),
             split="train")
    
        raws = list(self.pipe(KeyDataset(dataset, "train")))

        return [[self.__post_process(x, inputs[i]) for x in ones] for (i,ones) in enumerate(raws)]

    def __check_model_exist(self) -> bool:
        logging.info(os.path.join(os.getcwd(), MODEL_ZIP_NAME))
        return os.path.isfile(os.path.join(os.getcwd(), MODEL_ZIP_NAME))

    def __check_model_checkpoint_exist(self) -> bool:
        return os.path.isdir(os.path.join(os.getcwd(), MODEL_PATH, MODEL_NAME))

    def __post_process(self, pipe_result, sentences) -> dict:
        logging.info(pipe_result)
        raw = NerRawResult(
                **pipe_result
                )
        return raw.to_NerResult(sentences).to_dict()


        

modelInstance = None

def getNerModel() -> NerModel:
    global modelInstance

    if modelInstance is None:
        modelInstance = NerModel()

    return modelInstance
    

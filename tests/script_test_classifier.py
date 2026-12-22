# Modified from upstream for portable dataset paths.
from __future__ import print_function
import os
from pyAudioAnalysis import audioBasicIO
from pyAudioAnalysis import MidTermFeatures
from pyAudioAnalysis import audioTrainTest as aT
from pyAudioAnalysis import audioSegmentation as aS
import matplotlib.pyplot as plt
import argparse

def parseArguments():
    parser = argparse.ArgumentParser(prog='PROG')
    parser.add_argument('-d', '--data_folder',
                        default=os.environ.get('PYAUDIOANALYSIS_DATA_ROOT'),
                        help="Path to the extracted pyAudioAnalysisData directory")
    parser.add_argument('-c' , '--classifier_type', nargs=None, required=True, 
                        choices = ["knn", "svm", "svm_rbf", "randomforest", "extratrees", "gradientboosting"],
                        help="Classifier type")
    args = parser.parse_args()
    if not args.data_folder or not os.path.isdir(args.data_folder):
        parser.error("Provide a dataset directory with -d or PYAUDIOANALYSIS_DATA_ROOT")
    args.data_folder = os.path.join(os.path.abspath(args.data_folder), "")
    return args



if __name__ == '__main__':
    args = parseArguments()
    root_data_path = args.data_folder
    classifier_type = args.classifier_type
    classifier_path = "sm_" + classifier_type
    aT.extract_features_and_train([root_data_path + "SM/speech", root_data_path + "SM/music"],
                                  1.0, 1.0, 0.2, 0.2, classifier_type,
                                  classifier_path, False)

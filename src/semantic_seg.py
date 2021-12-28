""" Semantic segmentation code for use with ROS1 "objectrecognition" node.

Note: only the first part of this script is needed for the ROS node.
      The reminder (delinated in comments below) is for stand-alone testing.

REFERENCES:
    (Mukhoti 2019) Mukhoti and Gal "Evaluating Bayesian Deep Learning Methods for Semantic Segmentation"

SEE ALSO:
     Confluence page with model weights: https://confluence.xrcs.jhuapl.edu/confluence/pages/viewpage.action?spaceKey=SLAMR01&title=ade20k-MobileNetV2dilated-c1_deepsup

INFUTURE:
  - Monte Carlo over multiple calls.
  - Only need subset of forward pass for MC samples with late dropout layers
  - restore multi-scale evaluation (perhaps over MC samples) if we continue to under-perform using fixed-size image.  
  - bootstrap (and/or other UQ methods)


COMMAND-LINE EXAMPLES:
 Single image demo:
   python semantic_seg.py   

 Image dataset demo:
   see run_on_dataset.sh
"""

import numpy as np

import torch
import torch.nn as nn
from torchvision import transforms
from torch.utils.data import Dataset, DataLoader

import cv2
import sys
import os
import time
import pickle
from PIL import Image
from pdb import set_trace

from mit_semseg.models import ModelBuilder, SegmentationModule


# INFUTURE: consolidate with LabelMapper in simulation codes!
class ADE150_Labels():
    def __init__(self):
        self.N_CLASSES = 150    # currently we build upon SceneParse150

        # SceneParse150 class labels
        # https://docs.google.com/spreadsheets/d/1se8YEtb2detS7OuPE86fXGyD269pMycAWe2mtKUj2W8/edit#gid=0
        self.Y_TO_NAME = { 
                     1 : 'wall',
                     2 : 'building',
                     4 : 'floor',
                     6 : 'ceiling',
                     8 : 'bed',
                     9 : 'window',
                     11 : 'cabinet',
                     13 : 'person',
                     15 : 'door',
                     16 : 'table',
                     18 : 'plant',
                     19 : 'curtain',
                     20 : 'chair',
                     23 : 'picture',
                     24 : 'sofa',
                     25 : 'shelf',
                     28 : 'mirror',
                     29 : 'rug',
                     31 : 'armchair',
                     32 : 'seat',
                     34 : 'desk',
                     36 : 'wardrobe',
                     31 : 'armchair',
                     32 : 'seat',
                     34 : 'desk',
                     76 : 'swivel;chair',
                     }
        self.NAME_TO_Y = {v : k for  k, v in self.Y_TO_NAME.items()}



class InteriorSceneSegmentation(ADE150_Labels):
    """Semantic segmentation capability, focused upon interior scenes."""

    def __init__(self, weights_dir, img_rows=480):
        ADE150_Labels.__init__(self)

        # note: default image size from ROS will be 480x840 (HxW)

        encoder = ModelBuilder.build_encoder(
                arch='mobilenetv2dilated',
                fc_dim=320,
                weights=os.path.join(weights_dir, 'encoder_epoch_20.pth'))
        decoder = ModelBuilder.build_decoder(
                arch='c1_deepsup',
                fc_dim=320,
                num_class=self.N_CLASSES,
                weights=os.path.join(weights_dir, 'decoder_epoch_20.pth'),
                use_softmax=True)

        crit = nn.NLLLoss(ignore_index=-1)
        self.model = SegmentationModule(encoder, decoder, crit)

        if torch.cuda.is_available():
            self.model = self.model.to('cuda')
        self.model.eval()

        self.img_rows = img_rows
        self.normalize = transforms.Normalize(
                mean=[0.485, 0.456, 0.406], 
                std=[0.229, 0.224, 0.225])


    def _preprocess_image(self, img):
        """Prepare single image for semantic seg.  This happens on the CPU.

        Parameters
        ----------
          img : np.array (Height x Width x 3) 

        Returns
        -------
          pre-processed PyTorch tensor  (CxHxW)
        """
        if img.shape[0] != self.img_rows:
            # resize, preserving aspect ratio
            scale_factor = self.img_rows / img.shape[0]
            cols = np.floor(img.shape[1] * scale_factor).astype(np.uint)
            dsize = (cols, self.img_rows) # note: cv2 wants (width x height)
            img = cv2.resize(img, dsize=dsize, interpolation=cv2.INTER_CUBIC)

        img = np.float32(np.array(img)) / 255.  # [0,255] -> [0,1]
        img = img.transpose(2, 0, 1)
        torch_tensor = self.normalize(torch.from_numpy(img.copy()))
        return torch_tensor


    def collapse_labels(self, y):
        remap = {'armchair' : 'chair', 
                'seat' : 'chair',
                'swivel;chair' : 'chair'}

        try:
            y_out = y.clone()  # for pytorch
        except:
            y_out = y.copy()   # for numpy

        for key, value in remap.items():
            v0 = self.NAME_TO_Y[key]
            v1 = self.NAME_TO_Y[value]
            y_out[y_out == v0] = v1

        return y_out


    def predict_gpu(self, img, segSize, num_mc=1, pe_thresh=2.5):
        """Forward pass with image data on board GPU.

        For use by external entities that have data on GPU already (e.g. Lightning
        data loaders, self.predict).

        Image should *already be normalized* and live in [0,1]^d!!

        Parameters:
           img   : PyTorch tensor : 1 x C x H x W, with C=3, pixels in [0,1]

        Returns:
           y_hat : PyTorch tensor : H x W  (class estimate)
           pe    : PyTorch tensor : H x W  (predictive entropy)
           mi    : PyTorch tensor : H x W  (mutual information)
        """
        N, C, H, W = img.shape
        assert N==1 and img.is_cuda

        # --= forward pass =--
        with torch.no_grad():
            feed_dict = {'img_data' : img}
            scores = torch.zeros(num_mc, self.N_CLASSES, H, W).cuda(non_blocking=True)

            for ii in range(num_mc):
                scores[ii,:,:,:] = self.model(feed_dict, segSize=segSize)

                for m in self.model.modules():
                    if 'Dropout' in str(type(m)):
                        m.train()  # MC resample

            # class estimates
            scores_avg = torch.mean(scores, dim=0)   # note: implicit squeeze on dim 0 (the MC dimension)
            _, y_hat = torch.max(scores_avg, dim=0)
            y_hat = y_hat + 1 # make class estimates 1-based (recall 0 is "no estimate")

            # uncertainty metrics (Mukhoti 2019)
            #  pe := predictive entropy
            #  mi := mutual information between predictive distribution and posterior over network weights
            pe = scores_avg * torch.log(scores_avg)
            pe = -torch.sum(pe, dim=0)
            mi = torch.sum(torch.sum(scores * torch.log(scores), dim=0), dim=0) / num_mc
            mi = pe + mi

        # --= post-processing =--
        # INFUTURE: more research/work needed here
        if pe_thresh > 0:
            y_hat[pe >= pe_thresh] = 0

        y_hat = self.collapse_labels(y_hat)

        return {'pred': scores_avg, 'y_hat': y_hat, 'pe': pe, 'mi': mi}


    def predict(self, img_cpu, segSize=None, num_mc=1):
        """Runs forward prediction on a single image that currently resides on CPU.
        ROS node interacts with semantic seg via this method.

        Parameters:
           img : numpy array : H x W x C, where C=3 and pixels in [0,255]

        INFUTURE: add depth information (once updates have been made on ROS side; see email Mar. 29)
        """
        # CPU -> GPU
        img_cpu = self._preprocess_image(img_cpu)
        img_cpu = img_cpu.unsqueeze(0)  # add batch dimension
        img = img_cpu.cuda(non_blocking=True)

        N, C, H, W = img.shape
        segSize = (H, W)

        # forward pass
        out = self.predict_gpu(img, segSize=segSize, num_mc=num_mc)
        y_hat, pe, mi = out['y_hat'], out['pe'], out['mi']

        # GPU -> CPU
        y_hat = y_hat.cpu().numpy().astype('uint8')
        pe = pe.cpu().numpy()
        mi = mi.cpu().numpy()

        #==================================================
        # Post-processing
        #==================================================
        # INFUTURE: move post-processing to gpu!

        #--------------------------------------------------
        # "Tracking" distributions / hysteresis
        #--------------------------------------------------
        # TODO (maybe CRF?)

        #--------------------------------------------------
        # Noise removal
        #--------------------------------------------------
        # INFUTURE: optimize (e.g. run opening on GPU via PyTorch before bringing back to CPU??)
        # https://stackoverflow.com/questions/56235733/is-there-a-tensor-operation-or-function-in-pytorch-that-works-like-cv2-dilate
        structure = [self.NAME_TO_Y['wall'], self.NAME_TO_Y['floor'], self.NAME_TO_Y['ceiling']]
        classes_to_filter = [c for c in np.unique(y_hat) if c not in structure]
        kernel = np.ones((12,12), np.uint8)

        y_hat_filt = np.zeros_like(y_hat)
        for ci in structure:
            y_hat_filt[y_hat == ci] = ci
        for ci in classes_to_filter:
            mask = cv2.morphologyEx((y_hat == ci).astype(np.uint8), cv2.MORPH_OPEN, kernel).astype(bool)
            if np.any(mask):
                y_hat_filt[mask > 0] = ci

        return {'y_hat': y_hat_filt, 'pe': pe, 'mi': mi}

#===============================================================================
# Everything that follows is for stand-alone testing / analysis 
# (i.e. *not* needed to run ROS node)
#===============================================================================


def _demo_one_image(weights_dir, image_path, output_path, num_MC):
    print('--- SINGLE IMAGE DEMO ---')
    img = cv2.imread(image_path)
    img_rows = img.shape[0]
    img_cols = img.shape[1]

    iss = InteriorSceneSegmentation(weights_dir, img_rows=img_rows)
    print('input image: %d x %d \nSeg. input:  %d x W' % (img.shape[0], img.shape[1], iss.img_rows))
    for ii in range(5):
        # first invocation may be slower so run a few times to get a decent timing estimate
        tic = time.time()
        result = iss.predict(img, num_mc=num_MC)
        elapsed = time.time() - tic
        print('runtime: %0.2g (#MC=%d, result: %dx%d)' % (elapsed, num_MC, result['y_hat'].shape[0], result['y_hat'].shape[1]))
    cv2.imwrite(output_path, result['y_hat'])
    np.savez('iss', x=img, y_hat=result['y_hat'], pe=result['pe'], mi=result['mi'], allow_pickle=True)

    # Try again with smaller image
    half_size_WH = (int(img_cols/2), int(img_rows/2))   # cv2 wants (width,height)
    img_resized = cv2.resize(img, dsize=half_size_WH, interpolation=cv2.INTER_CUBIC)
    iss = InteriorSceneSegmentation(weights_dir, img_rows=int(img_rows/2))
    print('input image: %d x %d \nSeg. input:  %d x W' % (img_resized.shape[0], img_resized.shape[1], iss.img_rows))
    for ii in range(5):
        # first invocation may be slower so run a few times to get a decent timing estimate
        tic = time.time()
        result = iss.predict(img_resized, num_mc=num_MC)
        elapsed = time.time() - tic
        print('runtime: %0.2g (#MC=%d, result: %dx%d)' % (elapsed, num_MC, result['y_hat'].shape[0], result['y_hat'].shape[1]))


def _demo_one_video(weights_dir, video_path, output_path, num_MC):
    N_FRAMES_MAX = np.inf
    #N_FRAMES_MAX = 500
    N_ROWS = 480

    # compute frame count to enable progress bar
    cap = cv2.VideoCapture(video_path)
    ret, frame = cap.read()
    frame_cnt = 0
    while ret:
        frame_cnt += 1
        ret, frame = cap.read()
    print(f'frame count: {frame_cnt}')
    del cap

    if frame_cnt > N_FRAMES_MAX:
        print(f'truncating frame count to {N_FRAMES_MAX}');
        frame_cnt = N_FRAMES_MAX

    # do it
    iss = InteriorSceneSegmentation(weights_dir)
    cap = cv2.VideoCapture(video_path)
    all_results = []
    for ii in range(frame_cnt):
        ret, frame = cap.read()
        # resize frame here so that segmentation doesn't create large semantic map
        scale_factor = N_ROWS / frame.shape[0]
        cols = np.floor(frame.shape[1] * scale_factor).astype(np.uint)
        dsize = (cols, N_ROWS) # note: cv2 wants (width x height)
        frame = cv2.resize(frame, dsize=dsize, interpolation=cv2.INTER_CUBIC)
        # segment
        result = iss.predict(frame, num_mc=num_MC)
        result['x'] = frame
        all_results.append(result)
        printProgressBar(ii, frame_cnt, prefix='Progress')

    # save frames
    #if not output_path.endswith('.p'):
    #    output_path = output_path + '.p'
    #with open(output_path, 'wb') as fd:
    #    pickle.dump(all_results, fd)

    # save video
    fps = 15
    video_out = cv2.VideoWriter(output_path.replace('.p', '.mp4'),
            cv2.VideoWriter_fourcc(*'mp4v'), 
            fps, (frame.shape[1], frame.shape[0]*3), True)

    for ii in range(frame_cnt):
        x = all_results[ii]['x']
        pe = all_results[ii]['pe']
        pe_rgb = (all_results[ii]['pe'] * 40).astype(x.dtype)
        pe_rgb = np.tile(pe_rgb[:,:,np.newaxis], (1,1,3))
        y_hat = all_results[ii]['y_hat']
        y_hat[pe > 2.5] = 0
        y_hat[0,0:152] = np.arange(152) # force consistent label map for img2rgb
        y_hat = label2rgb(all_results[ii]['y_hat'], bg_label=0)
        y_hat = (255*y_hat).astype(x.dtype)
        #
        combo = np.vstack([x, y_hat, pe_rgb])
        video_out.write(combo)

    video_out.release()
    del video_out

    print(f'done! wrote results to {output_path}')



class SimpleDataset(Dataset):
    """ INFUTURE: depth, class labels"""
    def __init__(self, image_dir, label_dir, model):
        self.image_dir = image_dir
        self.label_dir = label_dir
        self.file_names = [x for x in os.listdir(image_dir) 
                if os.path.isfile(os.path.join(image_dir, x))]
        self.model = model

    def __len__(self):
        return len(self.file_names)

    def __getitem__(self, idx):
        image_fn = os.path.join(self.image_dir, self.file_names[idx])
        label_fn = os.path.join(self.label_dir, self.file_names[idx])
        label_fn = label_fn.replace('.jpg','.png') # assume labels are always .png

        img = cv2.imread(image_fn)
        labels = np.array(Image.open(label_fn).convert('P'))

        if (900 < img.shape[0]) or (900 < img.shape[1]):
            img = img[:900,:900] # to avoid CUDA out-of-memory on large images
            labels = labels[:900,:900]

        segSize = (img.shape[0], img.shape[1])
        return {'image': self.model._preprocess_image(img), 
                'labels': labels,
                'segSize': segSize}


def _demo_one_dataset(datset_name, img_dir, label_dir, n_max, ckpt_dir='../ckpt'):
    """ Evaluate all files in a directory.
    """
    model = InteriorSceneSegmentation(ckpt_dir)
    dataset = SimpleDataset(img_dir, label_dir, model)
    loader = DataLoader(dataset, batch_size=1, shuffle=False, num_workers=3)
    print('[info]: %s has %d images (#max=%d)' % (datset_name, len(dataset), n_max))

    #dataset_labels = globals()[dataset_name + '_Labels']
    #if dataset_labels is ADE150_Labels:
    #    dataset_labels = None
    #else:
    #    dataset_labels = dataset_labels()

    #--------------------------------------------------
    # variables to hold results and diagnostics
    all_results = []
    bins_ADE = np.arange(model.N_CLASSES+2)
    y_hat_cnt = np.zeros(model.N_CLASSES+1,dtype=np.int64)

    #--------------------------------------------------
    # process images
    for idx, batch in enumerate(loader):
        image = batch['image'].cuda()
        result = model.predict_gpu(image, segSize=image.shape[-2:], num_mc=1)

        x_rgb = batch['image'].squeeze(0).cpu().numpy()
        img_gray_ish = x_rgb[0] * 0.2989 + x_rgb[1] * 0.5870 + x_rgb[2] * 0.1140
        result['image'] = img_gray_ish
        result['y'] = batch['labels'].squeeze(0).cpu().numpy()

        # remap labels to ADE150 (only if needed)
        if dataset_name == 'Matterport3DLayout':
            result['y'] = remap_Matterport3DLayout_to_ADE150(result['y'])

        # only save images that are likely to be indoor scenes
        n_wall = np.sum(result['y'] == model.NAME_TO_Y['wall'])
        n_ceiling = np.sum(result['y'] == model.NAME_TO_Y['ceiling'])
        n_floor = np.sum(result['y'] == model.NAME_TO_Y['floor'])
        if (200 < n_wall) or (200 < n_ceiling) or (200 < n_floor):
            all_results.append(result)
            print('+', end='',flush=True)
            cnt, _ = np.histogram(result['y_hat'], bins_ADE)
            y_hat_cnt = y_hat_cnt + cnt
        else:
            print('.', end='',flush=True)

        # (optional) early stopping
        if np.isfinite(n_max) and len(all_results) >= n_max:
            break

    #--------------------------------------------------
    # summarize and save results
    print('\n\n[info]: most frequent estimates:')
    pct = y_hat_cnt / np.sum(y_hat_cnt)
    for ii in range(len(pct)):
        if pct[ii] >= 0.01:
            desc = model.Y_TO_NAME[ii] if ii in model.Y_TO_NAME else "%d" % ii
            print('%10s : %0.2f' % (desc, pct[ii]))

    print('\n[info]: writing results to file')
    pickle.dump(all_results, open(datset_name + '.p', 'wb'))
    np.savez(datset_name+'_stats', y_hat_cnt=y_hat_cnt)
    print('[info]: done!')


# Ref: https://stackoverflow.com/questions/3173320/text-progress-bar-in-the-console
def printProgressBar(iteration, total, prefix = '', suffix = '', decimals = 1, length = 100, fill = '█', printEnd = "\r"):
    """
    Call in a loop to create terminal progress bar
    @params:
        iteration   - Required  : current iteration (Int)
        total       - Required  : total iterations (Int)
        prefix      - Optional  : prefix string (Str)
        suffix      - Optional  : suffix string (Str)
        decimals    - Optional  : positive number of decimals in percent complete (Int)
        length      - Optional  : character length of bar (Int)
        fill        - Optional  : bar fill character (Str)
        printEnd    - Optional  : end character (e.g. "\r", "\r\n") (Str)
    """
    percent = ("{0:." + str(decimals) + "f}").format(100 * (iteration / float(total)))
    filledLength = int(length * iteration // total)
    bar = fill * filledLength + '-' * (length - filledLength)
    print(f'\r{prefix} |{bar}| {percent}% {suffix}', end = printEnd)
    # Print New Line on Complete
    if iteration == total:
        print()

#-------------------------------------------------------------------------------
if __name__ == "__main__":
    from skimage.color import label2rgb
    print('using pytorch version %s' % (torch.__version__))

    dataset_name = sys.argv[1]

    if dataset_name.upper() == 'NONE':
        # Process single file / video
        input_path = sys.argv[2] if len(sys.argv) > 2 else '../example_data/ADE_val_00000035.jpg'
        output_path = sys.argv[3] if len(sys.argv) > 3 else 'ADE_val_035_est.png'
        num_MC = 5
        if input_path.endswith('.mp4'):
            _demo_one_video('../ckpt', input_path, output_path, num_MC)
        else:
            _demo_one_image('../ckpt', input_path, output_path, num_MC)
    else:
        # Process an image dataset
        img_dir = sys.argv[2]
        labels_dir = sys.argv[3]
        n_max = np.Inf if len(sys.argv) < 4 else int(sys.argv[4])
        _demo_one_dataset(dataset_name, img_dir, labels_dir, n_max)

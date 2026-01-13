from operator import index
import math


class id_convertor():
    def __init__(self, width):
        self.width = width
        self.pl = width
        self.sl = width-1
        self.pid = (self.pl*self.pl+self.pl)//2
        self.sid = (self.sl*self.sl+self.sl)//2
    def change_width(self, width):
        self.width = width
        self.pl = width
        self.sl = width-1
        self.pid = (self.pl*self.pl+self.pl)//2
        self.sid = (self.sl*self.sl+self.sl)//2
    def id_to_index(self,id):
        nid = ""
        if(id<self.pid):
            l = int((math.pow(8*id+1,0.5)-1)//2)
            x = id - (l*l+l)//2
            y = l - x
            index = x + y*self.width
        else:
            rid = id - self.pid
            nid = self.sid - rid - 1
            nl = int((math.pow(8*nid+1,0.5)-1)//2)
            y = nid -((nl*nl+nl)//2+nl-self.width+1)
            l = 2*self.width-2-nl
            x = l - y
            index = x + y*self.width
        return index

    def index_to_id(self,index):
        x = index%self.width
        y = index//self.width
        l = x + y

        if(l<self.width):
            id = (l*l+l)//2+x
        else:
            nl = 2*self.width-2-l #count from bottom
            nid = (nl*nl+nl)//2+nl-(self.width-y-1) 
            rid = self.sid -nid-1
            id = self.pid + rid
        return id


class myQuaterTree:
    def __init__(self, grid_num):
        n = int(math.ceil(math.pow(grid_num, 0.5)))
        n_2 = n*n
        space_grid_num = int(4**math.ceil(math.log(n_2, 4)))
        layer_num = int(math.log(space_grid_num, 4))
        layer_num+=1
        self.layer_num = layer_num
        self.small_grid_num = grid_num
        self.small_grid_width = n
        self.big_grid_num = space_grid_num
        self.big_grid_width = int(pow(space_grid_num, 0.5))
        self.layers = []
        self.converter = id_convertor(self.small_grid_width)
        # print("layer_num: "+str(layer_num), "small_grid_num: "+str(self.small_grid_num), "small_grid_width: "+str(self.small_grid_width), "big_grid_width: "+str(self.big_grid_width), "big_grid_num: "+str(self.big_grid_num))
        
        for i in range(layer_num):
            tmp_array = []
            
            for j in range(int(4**i)):
                x = j%self.big_grid_width
                y = j//self.big_grid_width
                index = x + y*self.small_grid_width
                id = self.converter.index_to_id(index)
                # print("id: "+str(id), "index: "+str(index), "j: "+str(j), "x: "+str(x), "y: "+str(y),"small_grid_width: "+str(self.small_grid_width))
                if(x < self.small_grid_width and y < self.small_grid_width and id < self.small_grid_num):
                    tmp_array.append([id,False])
                    index+=1
                else:
                    tmp_array.append([-1,True])

            self.layers.append(tmp_array)
        for i in range(layer_num-1):
            i = layer_num-2-i
            self.check_layer(i)



    def check_layer(self,layer):
        next_layer_width = int(math.pow(2,layer+1))
        for j in range(int(4**layer)):
            self.layers[layer][j] = self.check_leaf(layer,j,next_layer_width)    

    def check_leaf(self,layer,index,next_layer_width = None):
        if layer == self.layer_num:
            return [index,True] # 最底部一层，设定为未完成
        if next_layer_width == None:
            next_layer_width = int(math.pow(2,layer+1))
        layer_width = int(math.pow(2,layer))
        begin_x = 2*(index%layer_width)
        begin_y = 2*(index//layer_width)
        top_left = self.layers[layer+1][begin_x + begin_y*next_layer_width]
        top_right = self.layers[layer+1][begin_x + begin_y*next_layer_width+1]
        top_bottom = self.layers[layer+1][begin_x + (begin_y+1)*next_layer_width]
        bottom_left = self.layers[layer+1][begin_x + (begin_y+1)*next_layer_width+1]
        if(top_left[0]==-1 and top_right[0]==-1 and top_bottom[0]==-1 and bottom_left[0]==-1):
            return [-1,True] # 底部叶子全为空，设定为已完成
        if(top_left[1] ==True and top_right[1] ==True and top_bottom[1] ==True and bottom_left[1] ==True):
            return [index,True] # 四个子节点都已完成，设定为已完成
        return [index,False] # 有子节点未完成，设定为未完成

    def get_leafs(self,layer,index):
        if layer == self.layer_num:
            return index
        layer_width = int(math.pow(2,layer))
        next_layer_width = int(math.pow(2,layer+1))
        begin_x = 2*(index%layer_width)
        begin_y = 2*(index//layer_width)
        index0 = begin_x + begin_y*next_layer_width
        index1 = begin_x + begin_y*next_layer_width+1
        index2 = begin_x + (begin_y+1)*next_layer_width
        index3 = begin_x + (begin_y+1)*next_layer_width+1
        top_left = self.layers[layer+1][index0]
        top_right = self.layers[layer+1][index1]
        bottom_left = self.layers[layer+1][index2]
        bottom_right = self.layers[layer+1][index3]
        return [[top_left[0],index0],[top_right[0],index1],[bottom_left[0],index2],[bottom_right[0],index3]]

    def print_layer(self,layer):
        for i in range(int(4**layer)):
            print(self.layers[layer][i], end=" ")
        print()
    def load_quater_tree(self,file_name):
        with open(file_name, "r") as f:
            lines = f.readlines()
            for line in lines:
                line = line.strip()
                if line.startswith("self."):
                    line = line.replace("self.","")
                    line = line.split(" = ")
                    self.__dict__[line[0]] = eval(line[1])
    
    def save_quater_tree(self,file_name):
        with open(file_name, "w") as f:
            for key in self.__dict__:
                f.write(key+" = "+str(self.__dict__[key])+"\n")
    def isDone(self):
        return self.layers[0][0][1] == True

    def recursive_found_false(self,layer,begin_x,begin_y,layer_width = None,debug = False):
        if layer_width == None:
            layer_width = int(math.pow(2,layer))
        index = begin_x + begin_y*layer_width
        if debug:
            print("进入layer ",layer,"begin_x:",begin_x,"begin_y:",begin_y,"index:",index)

        if(layer == self.layer_num): # 超出层数，无需递归
            if debug:
                print("超出层数，直接返回")
            return None,None
        
        if layer_width == None:
            layer_width = int(math.pow(2,layer))

        
        if(layer == self.layer_num-1): # 到达最底部一层，无需递归,且无需检查叶子,若为未完成，设定为已完成
            if self.layers[layer][index][1] == False:
                if debug:
                    print("到达最底部一层,未完成")
                return layer,index
            if debug:
                print("到达最底部一层,已完成")
            return None,None

        

        next_layer_width = int(math.pow(2,layer+1))
        if(self.layers[layer][index][1] == False):
            if debug:
                print("当前节点未完成,检查子节点")
            self.layers[layer][index] = self.check_leaf(layer,index,next_layer_width)
            if(self.layers[layer][index][1] == False):
                if debug:
                    print("子节点未完成,递归检查")
                if debug:
                    print("检查top_left")
                layer_ret,index_ret = self.recursive_found_false(layer+1,2*begin_x,2*begin_y,next_layer_width,debug)
                if(layer_ret != None):
                    if debug:
                        print("top_left 找到未完成节点")
                    return layer_ret,index_ret
                if debug:
                    print("检查top_right")
                layer_ret,index_ret = self.recursive_found_false(layer+1,2*begin_x+1,2*begin_y,next_layer_width,debug)
                if(layer_ret != None):
                    if debug:
                        print("top_right 找到未完成节点")
                    return layer_ret,index_ret
                if debug:
                    print("检查bottom_left")
                layer_ret,index_ret = self.recursive_found_false(layer+1,2*begin_x,2*begin_y+1,next_layer_width,debug)
                if(layer_ret != None):
                    if debug:
                        print("bottom_left 找到未完成节点")
                    return layer_ret,index_ret
                if debug:
                    print("检查bottom_right")
                layer_ret,index_ret = self.recursive_found_false(layer+1,2*begin_x+1,2*begin_y+1,next_layer_width,debug)
                if(layer_ret != None):
                    if debug:
                        print("bottom_right 找到未完成节点")
                    return layer_ret,index_ret
                if debug:
                    print("子节点均已完成")
                return layer,index
            else:
                if debug:
                    print("子节点已完成")
                return layer,index
        if debug:
            print("当前节点已完成")
        return None,None







        
        
if __name__ == "__main__":  
    tree = myQuaterTree(3)
    for layer_index in range(tree.layer_num):
        tree.print_layer(layer_index)
    print("layer_num: "+str(tree.layer_num))
    while not tree.isDone():
        layer,index = tree.recursive_found_false(0,0,0)
        #print("layer: "+str(layer)+" index: "+str(index))
        if layer != None:
            tree.layers[layer][index][1] = True

    



    


function ajax_image_to_hot_data(file, callback) {
    const formData = new FormData();
    formData.append('file', file);
    $.ajax({
        url: 'http://172.16.200.10:22010/api/img_to_hot',
        type: 'POST',
        data: formData,
        contentType: false,
        processData: false,
        success: function (response) {
            console.log('File uploaded successfully:', response);
            if (callback != null) {
                // response = {'data':[], mergeCells:[]}
                callback(response)
            }
        },
        error: function (xhr, status, error) {
            console.error('Error uploading file:', error);
        }
    });
}

let hot_instance = null

function ajax_hot_to_html(data, callback) {
    $.ajax({
        url: 'http://172.16.200.10:22010/api/hot_to_html',
        type: 'POST',
        contentType: 'application/json;charset=UTF-8',
        data: JSON.stringify(data),
        processData: false,
        success: function (response) {
            // console.log('hot_to_html successfully');
            console.log('hot_to_html successfully:', response);
            if (callback != null) {
                callback(response)
            }
        },
        error: function (xhr, status, error) {
            console.error('Error uploading file:', error);
        }
    });
}

function load_data_to_hot(response) {
    // response = {'data':[], mergeCells:[]}
    console.log(response)
    $('#hot_container').empty()

    const hotContainer = document.getElementById('hot_container');
    console.log('new hot_instance')
    hot_instance = new Handsontable(hotContainer, {
        data: response.data,
        mergeCells: response.mergeCells,
        licenseKey: 'non-commercial-and-evaluation',
        autoColumnSize: true,
        rowHeaders: false,
        colHeaders: false,
        contextMenu: true,
    });
}

function img_show(file_blob) {
    // 创建一个 <img> 元素来展示图片
    console.log("img_show")
    const reader = new FileReader();
    reader.onload = function (e) {
        console.log("img_show reader.onload ")
        let imageDisplay = document.getElementById('img_show');
        let imgElement = document.createElement('img');
        imgElement.src = e.target.result;
        imageDisplay.innerHTML = '';
        imageDisplay.appendChild(imgElement);
    }
    reader.readAsDataURL(file_blob);
}

$(document).ready(function () {
    // 选择图片按钮 =========================================
    $('#file_input').on('change', function (event) {
        console.log('change')
        $('#result_html').empty()

        const fileInput = $(this)[0];

        if (fileInput.files && fileInput.files[0]) {
            let file_blob = fileInput.files[0]
            img_show(file_blob);
            ajax_image_to_hot_data(file_blob, load_data_to_hot)
        }
    });

    // check_html 按钮 =========================================
    $('#check_html').on('click', function () {
        console.log('save-hot click')
        if (hot_instance == null) {
            alert('not table exist')
            return
        }
        console.log('allCells', hot_instance.getData())
        console.log('allCellsInfo', hot_instance.getCellsMeta());
        // Get the MergeCells plugin instance
        const collection = hot_instance.getPlugin('mergeCells').mergedCellsCollection
        console.log('collection', collection)
        const mergedCells = []
        collection.mergedCells.forEach(e => {
            mergedCells.push({
                'row': e.row,
                'col': e.col,
                'rowspan': e.rowspan,
                'colspan': e.colspan,
            })
        })
        console.log('mergedCells', mergedCells)

        ajax_hot_to_html({
            'allCells': hot_instance.getData(),
            'allCellsInfo': hot_instance.getCellsMeta(),
            'mergedCells': mergedCells
        }, function (response) {
            $('#result_html').html(response)
        });
    });

    // 监听 ctrl+v 剪贴板 ==================================================
    document.addEventListener('paste', (event) => {
        console.log('剪贴板事件')
        let items = (event.clipboardData || event.originalEvent.clipboardData).items;

        for (let i = 0; i < items.length; i++) {
            if (items[i].type.indexOf('image') !== -1) {
                let file_blob = items[i].getAsFile();
                img_show(file_blob);
                ajax_image_to_hot_data(file_blob, load_data_to_hot)
            }
        }
    });
});

